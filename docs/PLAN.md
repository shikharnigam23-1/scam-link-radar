# Build plan and status

Live status board (kept up to date by Claude in the claude.ai project): https://claude.ai/artifact/XU86iofPFCC5hk2Gh4DRD5
Dates assume the presentation around Jan 6, 2027.

| Phase | Dates | Goal | Status |
|---|---|---|---|
| 0 Minimum setup | Dec 17-18 | Repo, VS Code + Colab extension, first data run | done |
| 1 Data collection | Dec 17-27 | ~3,000 scam + ~3,000 safe pages; crt.sh lookalike domains | in progress: 1,604 pages (864 scam, 740 safe) on 18 Dec |
| 2 Clean and embed | Dec 19-23 | notebook 02: cleaning, BoW, TF-IDF, Word2Vec, FastText, URL char n-grams | done (1,327 pages after cleaning); rerun when data grows |
| 3 Models | Dec 22-28 | notebook 03: NB, KNN, DT, RF, SVM, ANN x 4 feature sets; best model saved | done, plus 03b tuning: SVM F1 0.941 |
| 4 Scam types and fake bank sites | Dec 25-30 | notebook 04: K-means, PCA, cosine brand match, score new domains | done (8 scam types, 31 lookalike domains, 58% of known fakes caught) |
| 5 Dashboard | Dec 27-Jan 3 | Streamlit app, offline snapshot mode, deploy on Streamlit Community Cloud | built and tested on the Mac (19 Dec), snapshot ready; deploy to do |
| 6 Paper | Dec 20-Jan 4 | 6 pages in the conference template | to do |
| 7 Presentation | Jan 2-6 | slides, demo script, rehearsal | to do |

## Next steps
1. Keep running `notebooks/01_collect.ipynb` twice a day and `01b_new_domains.ipynb` once a day in browser Colab.
2. When the data grows: rerun 02, 03b and 04 on the Mac, then `python app/make_snapshot.py` to refresh the dashboard bundle.
3. Dashboard: try it (`.venv/bin/streamlit run app/app.py`), then deploy to Streamlit Community Cloud and test the QR game on 2 phones.
4. Improve the model (see `docs/DECISIONS.md`, "to improve next"), then polish the UI.
5. Start the paper (phase 6).

Decisions are logged in `docs/DECISIONS.md`.

## Where things run
- 01 and 01b: browser Colab (they need Google Drive and touch live websites).
- 02, 03, 04 and the dashboard: local Mac in VS Code, reading `data/pages.csv` downloaded from Drive.
- Dashboard on Streamlit Cloud: runs from `app/snapshot/` (no full data needed).
