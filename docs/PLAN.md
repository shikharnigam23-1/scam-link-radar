# Build plan and status

Live status board (kept up to date by Claude in the claude.ai project): https://claude.ai/artifact/XU86iofPFCC5hk2Gh4DRD5
Dates assume the presentation around Jan 6, 2027.

| Phase | Dates | Goal | Status |
|---|---|---|---|
| 0 Minimum setup | Dec 17-18 | Repo, VS Code + Colab extension, first data run | in progress |
| 1 Data collection | Dec 17-27 | ~3,000 scam + ~3,000 safe pages; crt.sh lookalike domains | in progress |
| 2 Clean and embed | Dec 19-23 | notebook 02: cleaning, BoW, TF-IDF, Word2Vec, FastText, URL char n-grams | to do |
| 3 Models | Dec 22-28 | notebook 03: NB, KNN, DT, RF, SVM, ANN x 4 feature sets; best model saved | to do |
| 4 Scam types and fake bank sites | Dec 25-30 | notebook 04: K-means, PCA, cosine brand match, score new domains | to do |
| 5 Dashboard | Dec 27-Jan 3 | Streamlit app, offline snapshot mode, deploy on Streamlit Community Cloud | to do |
| 6 Paper | Dec 20-Jan 4 | 6 pages in the conference template | to do |
| 7 Presentation | Jan 2-6 | slides, demo script, rehearsal | to do |

## Next steps
1. Run `notebooks/01_collect.ipynb` twice a day in browser Colab (File > Open notebook > GitHub); note the scam/safe counts.
2. Run `notebooks/01b_new_domains.ipynb` once a day in browser Colab (crt.sh lookalike domains into new_domains.csv).
3. Start `notebooks/02_clean_embed.ipynb` (prompts for each step are on the status board).

## Where things run
- 01 and 01b: browser Colab (they need Google Drive and touch live websites).
- 02, 03, 04 and the dashboard: local Mac in VS Code, reading `data/pages.csv` downloaded from Drive.
