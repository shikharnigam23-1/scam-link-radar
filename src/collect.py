"""Safe page fetcher shared by the notebooks and the Streamlit app.
Reads HTML text only: no JavaScript, nothing clicked, 10 s timeout, 2 MB cap."""
import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

headers = {"User-Agent": "MBA-Business-Analytics-Class/1.0 (Educational research; Python requests)"}
MAX_BYTES = 2_000_000
SKIP_EXT = (".apk", ".exe", ".zip", ".rar", ".msi", ".dmg", ".pdf", ".jar", ".bin", ".sh")


def fetch_page(url):
    """Fetch ONE page safely and return its text features as a dict (or None if unusable)."""
    if urlparse(url).path.lower().endswith(SKIP_EXT):
        return None
    try:
        with requests.get(url, headers=headers, timeout=10, stream=True, allow_redirects=True) as r:
            ctype = r.headers.get("Content-Type", "")
            if r.status_code != 200 or "text/html" not in ctype:
                return None
            raw = r.raw.read(MAX_BYTES + 1, decode_content=True)
            if len(raw) > MAX_BYTES:
                return None
            final_url = r.url
            html = raw          # raw bytes: BeautifulSoup reads the page's own charset
    except Exception:
        return None
    return parse_html(html, url, final_url)

def parse_html(html, url, final_url=None):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):   # drop code, keep human-visible text
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    headings = " | ".join(h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2", "h3"]))[:1000]
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))[:5000]
    # form fields tell us what the page asks for (password, OTP, card number...)
    fields = []
    for inp in soup.find_all(["input", "select", "textarea"]):
        for attr in ("name", "id", "placeholder", "type", "aria-label"):
            v = inp.get(attr)
            if v and v not in ("hidden", "submit"):
                fields.append(str(v))
    host = urlparse(url).netloc
    links = [a["href"] for a in soup.find_all("a", href=True)]
    ext_links = [l for l in links if l.startswith("http") and host not in l]
    return {
        "url": url, "final_url": final_url or url,
        "title": title, "headings": headings, "text": text,
        "form_fields": " ".join(fields)[:500],
        "n_forms": len(soup.find_all("form")),
        "n_password": len(soup.find_all("input", {"type": "password"})),
        "n_links": len(links), "n_ext_links": len(ext_links),
        "n_words": len(text.split()),
    }
