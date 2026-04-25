import requests
from bs4 import BeautifulSoup
from email.utils import parsedate_to_datetime

HEADERS = {"User-Agent": "Mozilla/5.0"}
LIMIT_PER_SOURCE = 5

# ── FORMAT TANGGAL ──────────────────────────────
def format_pubdate(raw):
    if not raw:
        return ""
    try:
        dt = parsedate_to_datetime(raw)
        return dt.strftime("%d %b %Y, %H:%M")
    except Exception:
        return ""


# ── RSS HELPER ──────────────────────────────────
def get_text(item, tags):
    for tag in tags:
        node = item.find(tag)
        if node and node.text:
            return node.text.strip()
    return ""


# ── RSS SCRAPER ─────────────────────────────────
def scrape_rss(url, sumber):
    hasil, seen = [], set()
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.content, "lxml-xml")
        for item in soup.find_all("item"):
            judul = get_text(item, ["title"])
            link  = get_text(item, ["link", "guid"])
            # "date" ditambahkan untuk fix Antara yang pakai tag berbeda
            pubdate = get_text(item, ["pubDate", "date"])
            if not judul or not link or link in seen:
                continue
            seen.add(link)
            hasil.append({
                "Judul"  : judul,
                "Link"   : link,
                "Sumber" : sumber,
                "Tanggal": format_pubdate(pubdate),
            })
            if len(hasil) >= LIMIT_PER_SOURCE:
                break
    except Exception as e:
        print(f"[{sumber}] error:", e)
    return hasil


# ── SUMBER BERITA ────────────────────────────────
def scrape_detik():
    return scrape_rss("https://inet.detik.com/rss", "Detik")

def scrape_cnn():
    return scrape_rss("https://www.cnnindonesia.com/teknologi/rss", "CNN Indonesia")

def scrape_tempo():
    return scrape_rss("https://rss.tempo.co/tekno", "Tempo")

from datetime import datetime, timedelta

def parse_antara_date(raw):
    raw = raw.lower().strip()
    if not raw:
        return ""
    
    now = datetime.now()
    
    try:
        if 'detik lalu' in raw:
            s = int(raw.split()[0])
            dt = now - timedelta(seconds=s)
            return dt.strftime("%d %b %Y, %H:%M")
        elif 'menit lalu' in raw:
            m = int(raw.split()[0])
            dt = now - timedelta(minutes=m)
            return dt.strftime("%d %b %Y, %H:%M")
        elif 'jam lalu' in raw:
            h = int(raw.split()[0])
            dt = now - timedelta(hours=h)
            return dt.strftime("%d %b %Y, %H:%M")
        elif 'kemarin' in raw:
            dt = now - timedelta(days=1)
            parts = raw.split()
            if len(parts) > 1 and ':' in parts[1]:
                h, m = map(int, parts[1].split(':'))
                dt = dt.replace(hour=h, minute=m)
            return dt.strftime("%d %b %Y, %H:%M")
    except Exception:
        pass
        
    # Mapping nama bulan Indonesia jika formatnya tanggal biasa
    bulan_id = {
        'januari': 1, 'februari': 2, 'maret': 3, 'april': 4, 'mei': 5, 'juni': 6,
        'juli': 7, 'agustus': 8, 'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
    }
    for id_month, m_num in bulan_id.items():
        if id_month in raw:
            try:
                parts = raw.replace(',', '').split()
                d = int(parts[0])
                y = int(parts[2])
                if len(parts) > 3 and ':' in parts[3]:
                    h, m = map(int, parts[3].split(':'))
                    dt = datetime(y, m_num, d, h, m)
                else:
                    dt = datetime(y, m_num, d)
                return dt.strftime("%d %b %Y, %H:%M")
            except Exception:
                pass
                
    return raw.title()

def scrape_antara():
    # RSS feed Antara (tekno.xml) sudah jarang diupdate (berita lama),
    # jadi kita scrape langsung dari halaman webnya.
    hasil = []
    try:
        res = requests.get("https://www.antaranews.com/tekno", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.content, "html.parser")
        
        # Temukan artikel-artikel di halaman tekno
        for article in soup.find_all('div', class_='card__post__content'):
            title_tag = article.find('h2')
            if not title_tag or not title_tag.find('a'):
                continue
            
            judul = title_tag.text.strip()
            link = title_tag.find('a')['href']
            
            time_tag = article.find('div', class_='card__post__author-info')
            tanggal = ""
            if time_tag and time_tag.find('span'):
                raw_tanggal = time_tag.find('span').text.strip()
                tanggal = parse_antara_date(raw_tanggal)
            
            hasil.append({
                "Judul"  : judul,
                "Link"   : link,
                "Sumber" : "Antara",
                "Tanggal": tanggal,
            })
            if len(hasil) >= LIMIT_PER_SOURCE:
                break
    except Exception as e:
        print(f"[Antara] error:", e)
    return hasil

def scrape_cnbc():
    return scrape_rss("https://www.cnbcindonesia.com/tech/rss", "CNBC Indonesia")


# ── GABUNGKAN SEMUA ──────────────────────────────
def ambil_semua_data():
    data = []
    data.extend(scrape_detik())
    data.extend(scrape_cnn())
    data.extend(scrape_tempo())
    data.extend(scrape_antara())
    data.extend(scrape_cnbc())
    return data