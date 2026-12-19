# Tab 5: Model results. Tuned scores, F1 by model, confusion matrix, per-source accuracy, scam types, PCA.
import base64

import components as ui
import data


def img_tag(name):
    """A results/ figure as an inline image (so it shows inside our card), or an empty note."""
    p = data.image(name)
    if not p:
        return ui.empty(f"{name} not found. Run notebook 04.")
    b64 = base64.b64encode(p.read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b64}" alt="{name}">'


def render():
    tun = data.csv("tuning.csv")
    info = data.jsonfile("tuned_info.json", "models")
    ps = data.csv("per_source.csv")
    cm = data.confusion()
    test_n = sum(cm.values()) if cm else None
    ui.topbar("Model results", f"Test set: {test_n} pages" if test_n else "Test set")
    if tun is None or info is None:
        ui.html(ui.empty("Run notebook 03b to see model results."))
        return

    best = tun.sort_values("tuned_f1", ascending=False).iloc[0]
    off = ps[ps["source"] == "official_india"] if ps is not None else None
    kp = [("Best F1 (tuned " + data.esc(best["model"]) + ")", float(best["tuned_f1"]), "★", {"dec": 3}),
          ("Accuracy", round(float(best["accuracy"]) * 100, 1), "✓", {"tone": "g", "dec": 1, "post": "%"}),
          ("Precision", round(float(best["precision"]) * 100, 1), "◎", {"dec": 1, "post": "%"})]
    if off is not None and len(off):
        n = int(off["pages"].iloc[0])
        kp.append(("Official bank sites right", round(float(off["accuracy"].iloc[0]) * n), "⛨", {"tone": "a", "post": f"/{n}"}))
    else:
        kp.append(("Recall", round(float(best["recall"]) * 100, 1), "⛨", {"tone": "a", "dec": 1, "post": "%"}))
    ui.html(ui.kpi_row(kp))

    t = tun.sort_values("tuned_f1", ascending=False)
    f1 = ui.bar_rows([(data.esc(m.replace("ANN (MLP)", "ANN")), float(v)) for m, v in zip(t["model"], t["tuned_f1"])],
                     maxv=1, fmt="{:.3f}", hot_first=True)
    if cm:
        cmh = f"""<div class="cm"><span></span><span class="lbl">Said scam</span><span class="lbl">Said safe</span>
          <span class="lbl">Real scam</span><div class="c" style="background:color-mix(in srgb,var(--red) 22%,transparent)" data-count="{cm['tp']}">{cm['tp']}</div>
          <div class="c" style="background:var(--track)" data-count="{cm['fn']}">{cm['fn']}</div>
          <span class="lbl">Real safe</span><div class="c" style="background:var(--track)" data-count="{cm['fp']}">{cm['fp']}</div>
          <div class="c" style="background:color-mix(in srgb,var(--green) 20%,transparent)" data-count="{cm['tn']}">{cm['tn']}</div></div>
          <div class="note">Real counts from the saved tuned model on the {test_n} test pages.</div>"""
    else:
        cmh = ui.empty("Confusion matrix needs the saved tuned model.")
    ui.html(f"""<div class="grid halves" style="margin-top:18px">
      <div class="card" style="--n:4"><h3>F1 by model</h3><div class="sub">Tuned, page text plus web address, test set</div>
        <div style="margin-top:12px">{f1}</div><div class="note">Bars start at zero.</div></div>
      <div class="card" style="--n:5"><h3>Where the {data.esc(best['model'])} goes wrong</h3><div class="sub">Confusion matrix on the test set</div>{cmh}</div></div>""")

    # default vs tuned, and accuracy per source (hard official bank pages vs big homepages)
    rows = "".join(f'<tr style="--r:{i}"><td>{data.esc(r.model)}</td><td>{r.default_f1:.3f}</td><td><b>{r.tuned_f1:.3f}</b></td>'
                   f'<td class="{"green" if r.change > 0 else ""}">{r.change:+.3f}</td><td>{r.cv_f1:.3f}</td></tr>'
                   for i, r in enumerate(t.itertuples()))
    comp = f'<table><thead><tr><th>Model</th><th>Default F1</th><th>Tuned F1</th><th>Change</th><th>CV F1</th></tr></thead><tbody>{rows}</tbody></table>'
    src = ui.empty("Run notebook 03 for per-source results.") if ps is None else ui.bar_rows(
        [(f"{data.esc(s)} ({lab}, {n})", a * 100) for lab, s, n, a in zip(ps["label"], ps["source"], ps["pages"], ps["accuracy"])],
        maxv=100, fmt="{:.0f}%")
    ui.html(f"""<div class="grid halves" style="margin-top:18px">
      <div class="card" style="--n:6"><h3>Default vs tuned</h3><div class="sub">GridSearchCV, 5 folds, F1 on the test set</div>{comp}</div>
      <div class="card" style="--n:7"><h3>Accuracy by source</h3><div class="sub">official_india = real Indian bank and government pages (the hard safe ones)</div>
        <div style="margin-top:8px">{src}</div></div></div>""")

    ui.html(f"""<div class="grid halves figs" style="margin-top:18px">
      <div class="card" style="--n:8"><h3>Scam types found by K-means</h3><div class="sub">PCA view of the scam pages, coloured by cluster</div>{img_tag("pca_scam_clusters.png")}</div>
      <div class="card" style="--n:9"><h3>Scam vs safe in two dimensions</h3><div class="sub">PCA of TF-IDF and FastText vectors</div>{img_tag("pca_scam_vs_safe.png")}</div></div>""")
