# Tab 1: Project and team. Big title, radar with blips from the newest scam rows, 9 equal team cards.
from urllib.parse import urlparse

import components as ui
import data

# Shikhar first, then everyone in the order he gave. Every card is the same size; nobody is marked as lead.
TEAM = [("Shikhar Nigam", "MBA/3066/11"), ("Raj Sarania", "MBA/4055/11"), ("Abhinav Karela", "MBA/3001/11"),
        ("Vartul", "MBA/3077/11"), ("Mohona Das", "MBA/3041/11"), ("Stewart", "MBA/1078/11"),
        ("Ewan", "MBA/4017/11"), ("Manan Verma", "MBA/2044/11"), ("Priyal Rathore", "MBA/3053/11")]
HUES = [("#0a84ff", "#bf5af2"), ("#2f6bff", "#59a3ff"), ("#7c4dff", "#2f6bff"), ("#00b4d8", "#2f6bff"), ("#ff4d61", "#ff8a5c"),
        ("#35e3a3", "#00b4d8"), ("#ffb547", "#ff4d61"), ("#59a3ff", "#35e3a3"), ("#c04dff", "#ff4d61")]
BLIP_SPOTS = [(68, 28, .35), (30, 36, 3.2), (24, 66, 2.5), (80, 52, 1.0)]


def words(text, start):
    """Split a headline into words that slide up from behind a mask, one after another."""
    out = []
    for i, w in enumerate(text.split()):
        out.append(f'<span class="wd"><span style="--w:{start + i}">{w}</span></span>')
    return " ".join(out), start + len(text.split())


def short(url, n=18):
    host = urlparse(str(url)).netloc.removeprefix("www.")
    return data.esc(host if len(host) <= n else host[: n - 1] + "…")


def render():
    ui.topbar("Project and team", "Model live: tuned SVM")
    k = data.kpis() or {}
    info = data.jsonfile("tuned_info.json", "models") or {}
    l1, n = words("Scam Link and", 0)
    l2, _ = words("Fake Bank Site Radar", n)

    # radar blips: the newest scam addresses from our dataset, plus one official site in green
    f = data.feed(8)
    hosts = [short(u) for u in f["url"].head(4)] if f is not None and len(f) else []
    blips = "".join(f'<div class="blip" style="left:{x}%;top:{y}%;--d:{d}s"><span>{h}</span></div>'
                    for (x, y, d), h in zip(BLIP_SPOTS, hosts))
    blips += '<div class="blip s" style="left:62%;top:70%;--d:1.6s"><span>onlinesbi.sbi</span></div>'

    chips = ["Advanced Business Analytics", "MBA group project"]
    if k.get("pages"):
        chips.append(f"{k['pages']:,} pages collected")
    if info.get("test_f1"):
        chips.append(f"Best F1 {info['test_f1']:.3f}")
    ui.html(f"""<div class="card hero"><div>
        <h2>{l1}<span class="line2">{l2}</span></h2>
        <p>We read the text of live scam pages, teach six classic models to tell scam from safe, and flag new websites
        that copy Indian banks before they reach your phone.</p>
        <div class="chips">{''.join(f'<span class="chip">{c}</span>' for c in chips)}</div></div>
        <div class="radar"><div class="beam"></div>{blips}</div></div>""")

    cards = "".join(
        f'<div class="card member" style="--i:{i}"><div class="av" style="--c1:{c1};--c2:{c2}">'
        f'{"".join(w[0] for w in nm.split())[:2].upper()}</div><div><div class="nm">{nm}</div><div class="roll">{roll}</div></div></div>'
        for i, ((nm, roll), (c1, c2)) in enumerate(zip(TEAM, HUES)))
    ui.html(f'<div class="team-h"><h3>Team</h3><span class="sub">{len(TEAM)} members</span></div>'
            f'<div class="grid members">{cards}</div>')
