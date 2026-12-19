# Scam Link and Fake Bank Site Radar

MBA group project for Advanced Business Analytics. Goal: predict whether a web page is a **scam or safe** mainly from its **text** (NLP is required by the professor), with the URL as a second signal, and flag new websites that imitate Indian banks and brands. Deliverables: 4 Colab notebooks, a live Streamlit dashboard, and a 6-page conference-style paper.

Read `docs/PLAN.md` for the phases, steps and current status before starting work.

## How the owner works
- Shikhar vibe-codes most of the code. Explain what you change in plain words, keep code simple and well commented (every block gets a short comment saying what it does), in the style of the class lecture code: requests, BeautifulSoup, pandas, scikit-learn, nltk, gensim, matplotlib/seaborn.
- Where things run:
  - `01_collect` and `01b_new_domains` (they touch live websites) run ONLY in **Google Colab in the browser** (opened from GitHub). They save `pages.csv` and `new_domains.csv` to Google Drive (`MyDrive/ABA_Scam_Radar`). `drive.mount()` does not work through the VS Code Colab extension.
  - `02`, `03`, `04` and the Streamlit app run **locally on the Mac** in VS Code (Python 3.12 venv, `pip install -r requirements.txt`). They only read text from the CSVs, never visit websites. Before running, Shikhar downloads the latest `pages.csv` and `new_domains.csv` from Drive into `data/`.
  - Local paths: data in `data/`, features in `data/features/`, models in `models/` (`best_model.pkl`, `vectorizer.pkl`), tables and figures in `results/`. Never commit CSVs or .pkl files (see .gitignore). Only exception (Shikhar, Dec 19): the small deploy snapshot in `app/snapshot/` (trained models + summary tables + sample rows with text only, made by `app/make_snapshot.py`) so the app runs on Streamlit Community Cloud.
- Only use algorithms taught in the course: Naive Bayes, KNN, Decision Tree, Random Forest, SVM, ANN (MLPClassifier), PCA, K-means, BoW, TF-IDF, cosine similarity, Word2Vec, FastText. BERT is optional, only at the end.

## Safety rules (never relax these)
- Scam pages are fetched only from Colab, with `requests` (see `src/collect.py`): HTML text only, no JavaScript, no clicking, no form submits, 10 s timeout, 2 MB cap, `text/html` only, skip .apk/.exe/.zip and similar.
- Never open a scam URL in a browser, never render fetched HTML in the dashboard (show text only), never use Selenium/Playwright on scam pages.

## Dataset columns (pages.csv)
url, final_url, title, headings, text, form_fields, n_forms, n_password, n_links, n_ext_links, n_words, label (scam/safe), source (openphish / phishing_database / official_india / tranco), fetched_at

## Repo layout
- `notebooks/01_collect.ipynb` collect data (run twice a day for 7-10 days)
- `notebooks/01b_new_domains.ipynb` new lookalike bank/brand domains from crt.sh into new_domains.csv (run once a day)
- `notebooks/02_clean_embed.ipynb` cleaning + BoW, TF-IDF, Word2Vec, FastText, URL char n-grams
- `notebooks/03_models.ipynb` 6 models x 4 feature sets, one stratified 80/20 split (random_state=42), accuracy/precision/recall/F1, 5-fold CV for the best
- `notebooks/04_explore.ipynb` K-means scam types, PCA plot, cosine brand match, score crt.sh lookalike domains
- `src/` shared code; `app/app.py` Streamlit dashboard (4 tabs: live scam feed, check a link, fake bank sites, model results, plus an offline snapshot mode)
- `results/` tables and figures for the paper

## Watch out for
- Easy-safe bias: if safe pages are only big homepages, scores near 100% are not believable. Keep the `official_india` hard-safe pages and report per-source results.
- Leakage: fit vectorizers on the training split only; de-duplicate near-identical scam pages (same title + text) before splitting.

## Git
Commit in small steps with clear messages. Shikhar is the commit author.
