# Scam Link and Fake Bank Site Radar

**Is this web page a scam?** A live system that reads the text of a web page, turns it into numbers with NLP, and predicts *scam* or *safe*. It also flags brand-new websites that look like Indian banks and brands before scam links are even sent.

Group project for **Advanced Business Analytics (MBA)**.

## What it does
| Part | What it does | Course methods |
|---|---|---|
| Data collection | Confirmed scam pages from the OpenPhish live feed; real pages from the Tranco top-sites list and official Indian bank, UPI, courier and government sites; new lookalike domains from crt.sh certificate logs | Web scraping and APIs |
| Text features | Cleaning (tokenize, stopwords, lemmatize, n-grams), Bag of Words, TF-IDF, Word2Vec, FastText, URL character n-grams | Text mining, word embeddings |
| Classification | Naive Bayes, KNN, Decision Tree, Random Forest, SVM, ANN (6 models x 4 feature sets) | Supervised learning |
| Scam types | K-means clusters of scam pages, PCA plots, cosine similarity to the brand being copied | Unsupervised learning |
| Live dashboard | Streamlit app: live scam feed, check-a-link, fake bank sites, model results | Deployment |

## Repo layout
```
notebooks/   Colab notebooks, run in order (01_collect, 02_clean_embed, 03_models, 04_explore)
src/         shared Python code (safe page fetcher, text cleaning)
app/         Streamlit dashboard
data/        local copies of the dataset (CSV files are git-ignored; the dataset lives in Google Drive)
models/      saved models (git-ignored)
results/     tables and figures used in the paper
```

## Safety
Scam pages are fetched only from Google Colab with `requests`: HTML text only, no JavaScript, nothing clicked or submitted, 10-second timeout, 2 MB cap, HTML only. Never open a scam URL from the dataset in a browser.

## Run
- Notebooks: open them in Google Colab (File > Open notebook > GitHub).
- Dashboard: `pip install -r requirements.txt` then `streamlit run app/app.py`.
