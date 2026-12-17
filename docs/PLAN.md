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
1. Run `notebooks/01_collect.ipynb` twice a day; note the scam/safe counts.
2. Add the crt.sh collector cell (brand words: sbi, hdfc, icici, axis, kotak, paytm, phonepe, indiapost, irctc; last 3 days; append to new_domains.csv).
3. Start `notebooks/02_clean_embed.ipynb` (prompts for each step are on the status board).
