# Tab 2: Scam feed. Only rows from our own dataset (pages.csv), never a live download.
import pandas as pd

import components as ui
import data


def when(t):
    """Readable time like '18 Dec, 4:33 PM' (shown in India time)."""
    if pd.isna(t):
        return "–"
    t = pd.Timestamp(t).tz_convert("Asia/Kolkata")
    return t.strftime("%d %b, %I:%M %p").lstrip("0").replace(", 0", ", ")


def render():
    k = data.kpis()
    last = when(pd.Timestamp(k["last_fetch"])) if k and k.get("last_fetch") else "unknown"
    ui.topbar("Scam feed", f"From our dataset: last run {last}")
    if not k:
        ui.html(ui.empty("Run notebook 01 (Colab) and download pages.csv into data/ to see the feed."))
        return
    ui.html(ui.kpi_row([
        ("Pages collected", k["pages"], "▤"),
        ("Scam pages", k["scam"], "!", {"tone": "r", "colour": "red"}),
        ("Safe pages", k["safe"], "✓", {"tone": "g", "colour": "green"}),
        ("New in last run", k["new_last_run"], "↻", {"tone": "a", "pre": "+"}),
    ]))

    # newest scam rows: web address shown as plain text (escaped), never as a link
    f = data.feed(15)
    if f is None or not len(f):
        table = ui.empty("No scam rows yet. Run notebook 01.")
    else:
        rows = "".join(
            f'<tr style="--r:{i}"><td>{when(r.t)}</td><td class="mono urlcell" title="{data.esc(r.url)}">{data.esc(r.url.split("://")[-1])}</td>'
            f'<td>{data.esc(str(r.source))}</td><td>{data.esc(str(r.type))}</td><td>{ui.meter(r.score)}</td></tr>'
            for i, r in enumerate(f.itertuples()))
        table = (f'<table><thead><tr><th>Seen</th><th>Website</th><th>Source</th><th>Scam type</th><th>Model score</th></tr></thead>'
                 f'<tbody>{rows}</tbody></table>')

    cl = data.csv("scam_clusters.csv")
    if cl is None:
        types = ui.empty("Run notebook 04 to see scam types.")
    else:
        cl = cl.sort_values("pages", ascending=False)
        types = ui.bar_rows([(data.CLUSTER_NAMES.get(int(c), f"Type {c}"), int(p)) for c, p in zip(cl["cluster"], cl["pages"])])
        types += f'<div class="note">K-means on page text, {len(cl)} groups, {int(cl["pages"].sum())} scam pages.</div>'

    ui.html(f"""<div class="grid two" style="margin-top:18px">
      <div class="card" style="--n:4"><h3>Newest scam pages in our dataset</h3>
        <div class="sub">From pages.csv, last Colab run. Text only: scam pages are never opened or shown as web pages.
        Model score = web address model (0 to 1).</div>{table}</div>
      <div class="card" style="--n:5"><h3>Scam types in our dataset</h3><div class="sub">What the scam pages are about</div>
        <div style="margin-top:12px">{types}</div></div></div>""")
