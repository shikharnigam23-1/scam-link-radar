# Makes the small, safe bundle in app/snapshot/ so the dashboard runs on Streamlit Cloud without the
# full data/ and models/ folders. It holds numbers, tables, three small models and the NLTK word lists.
# No page text is copied. Run from the repo folder after the notebooks:  python app/make_snapshot.py
import json
import shutil
import sys
from pathlib import Path

import nltk

APP = Path(__file__).resolve().parent
sys.path.insert(0, str(APP))
import data  # noqa: E402  (reuses the same loaders the app uses)

SNAP = APP / "snapshot"
SNAP.mkdir(exist_ok=True)

# 1. numbers and the newest scam rows (address, source, scam type, score only: no page text)
assert not data.using_snapshot(), "Put pages.csv in data/ first: the snapshot is made from the full files."
(SNAP / "kpis.json").write_text(json.dumps(data.kpis(), indent=2))
data.feed(300).to_csv(SNAP / "feed.csv", index=False)
(SNAP / "confusion.json").write_text(json.dumps(data.confusion(), indent=2))

# 2. result tables and figures made by notebooks 03, 03b and 04
for name in ["tuning.csv", "model_scores.csv", "per_source.csv", "scam_clusters.csv", "new_domains_by_registered.csv",
             "new_domains_scored.csv", "explore_summary.json", "pca_scam_clusters.png", "pca_scam_vs_safe.png"]:
    if (data.RESULTS / name).exists():
        shutil.copy(data.RESULTS / name, SNAP / name)

# 3. the three small models the app uses, and the tuned model's info
for name in ["tuned_model.pkl", "url_model.pkl", "url_vectorizer.pkl", "tuned_info.json"]:
    shutil.copy(data.MODELS / name, SNAP / name)

# 4. NLTK stopwords + wordnet, so the app never downloads anything
corp = SNAP / "nltk_data" / "corpora"
corp.mkdir(parents=True, exist_ok=True)
for pkg in ["stopwords", "wordnet"]:
    src = next(Path(d) / "corpora" / f"{pkg}.zip" for d in nltk.data.path if (Path(d) / "corpora" / f"{pkg}.zip").exists())
    shutil.copy(src, corp / f"{pkg}.zip")

size = sum(p.stat().st_size for p in SNAP.rglob("*") if p.is_file()) / 1e6
print(f"Snapshot written to {SNAP} ({size:.1f} MB)")
