CSS = """
<style>
/* Basic font styling */
html, body, [class*="css"] {
    font-family: sans-serif;
}

h1 {
    font-weight: bold;
    margin-bottom: 1rem;
}

/* Button styling to match the blue button in the screenshot */
.stButton > button {
    background-color: #2196F3;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 0.5rem 1rem;
}
.stButton > button:hover {
    background-color: #0b7dda;
    color: white;
}

/* Table styling */
.news-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 1rem;
}

.news-table th, .news-table td {
    border: 1px solid #333;
    padding: 1rem;
    vertical-align: top;
}

.news-table th {
    font-weight: bold;
    text-align: left;
    font-size: 1.1rem;
}

.news-date {
    font-size: 0.8rem;
    color: #888;
    margin-bottom: 0.5rem;
}

.news-title {
    font-size: 1rem;
    font-weight: bold;
    margin-bottom: 1rem;
    line-height: 1.4;
}

.news-link {
    font-size: 0.85rem;
    color: #ccc;
    text-decoration: underline;
}

.news-link:hover {
    color: #fff;
}
</style>
"""