import streamlit as st  # type: ignore
import pandas as pd

from styles import CSS
from scraper import ambil_semua_data

# ── CONFIG ──────────────────────────────────────
st.set_page_config(page_title="Agregator Berita Teknologi", layout="wide")

# ── CSS ─────────────────────────────────────────
st.markdown(CSS, unsafe_allow_html=True)

# ── UI BRANDING ──────────────────────────────────
st.markdown("<h1>Berita Teknologi Indonesia</h1>", unsafe_allow_html=True)

# ── STATE MANAGEMENT ─────────────────────────────
if "berita" not in st.session_state:
    st.session_state.berita = []

if st.button("Cari Berita Teknologi"):
    with st.spinner("Mengambil data..."):
        st.session_state.berita = ambil_semua_data()

# ── RENDER CONTENT ───────────────────────────────
if st.session_state.berita:
    df = pd.DataFrame(st.session_state.berita).drop_duplicates(subset=["Judul"])
    
    sumber_list = ["Detik", "CNN Indonesia", "Tempo", "CNBC Indonesia", "Antara"]
    
    st.success(f"Berhasil mengambil {len(df)} berita dari {df['Sumber'].nunique()} sumber.")
    
    # Create HTML table
    html = '<table class="news-table">\n'
    # Header
    html += '  <tr>\n'
    for s in sumber_list:
        html += f'    <th>{s}</th>\n'
    html += '  </tr>\n'
    
    # Get max rows
    max_rows = 0
    grouped = {}
    for s in sumber_list:
        s_data = df[df['Sumber'] == s].to_dict('records')
        grouped[s] = s_data
        if len(s_data) > max_rows:
            max_rows = len(s_data)
            
    # Rows
    for i in range(max_rows):
        html += '  <tr>\n'
        for s in sumber_list:
            if i < len(grouped[s]):
                item = grouped[s][i]
                html += f'''    <td>
      <div class="news-date">{item['Tanggal']}</div>
      <div class="news-title">{item['Judul']}</div>
      <a class="news-link" href="{item['Link']}" target="_blank">Buka artikel -></a>
    </td>\n'''
            else:
                html += '    <td></td>\n'
        html += '  </tr>\n'
        
    html += '</table>'
    st.markdown(html, unsafe_allow_html=True)