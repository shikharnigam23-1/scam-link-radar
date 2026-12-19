# Decisions log

Newest first. Each line: date, the decision, who decided, and why (where it matters).

## 19 Dec 2026

### Dashboard design
- The dashboard copies the approved prototype (`docs/prototype/index.html`). It has 6 tabs in a glass sidebar, in this order: Project and team, Scam feed, Check a link, Fake bank sites, Model results, Human vs Machine. There are two themes, Black glass and White, with subtle Apple-style motion. (Shikhar)
- Team tab:
  - The project name is at the top.
  - Shikhar's name comes first, then everyone else in the order he gave.
  - Every card is the same size. Nobody is styled as leader. (Shikhar)
- The Scam feed shows only rows from our own dataset (`pages.csv`), never a live download. "Live" means "the latest data we collected". (Shikhar)
- Built as a Streamlit app (`app/app.py`) on the Mac with the real data and models. The cloud side does not touch `app/`, so the two never conflict. (Shikhar + project assistant)

### Game: Human vs Machine
- The game uses at least 20 website images and is made harder. (Shikhar)
- Result: 24 cards, 10 real and 14 fake. They are listed in `app/assets/game/cards.json` and built by `app/make_game_cards.py`.
- Real cards are screenshots of the official sites:
  - HDFC and India Post block automated browsers, so Shikhar took those two screenshots himself.
  - He also retook IRCTC and Flipkart without their pop-ups.
- Fake cards show the real site's screenshot with a scam address taken from our dataset (`new_domains.csv` phishing_database rows, `pages_clean.csv` scam rows). No scam site was ever opened.
- Some fake cards also get a typical scam banner or pop-up. Six fakes look exactly like the real page, so only the address gives them away.
- One trick card is real: HDFC on `now.hdfc.bank.in`.
- Flipkart and Income Tax have real cards only, because our dataset has no fake addresses for them. (Shikhar: "keep from my dataset only")
- Game results use a nickname leaderboard only. They last for the class session, with no Google Sheet or other permanent storage. (Shikhar)
- Class mode: open the projector with `?presenter=1`. It has controls for class mode on/off, Next card (all phones follow) and Reset. The presenter's own answers are not saved.

### Hosting and code
- Small trained models (`tuned_model.pkl`, `url_model.pkl`, `url_vectorizer.pkl`), a few result tables and the NLTK word lists are committed in `app/snapshot/` (12 MB), so the app runs on Streamlit Community Cloud. Everything in `models/` and `data/` stays out of git. (Shikhar)
- `scikit-learn` is pinned to 1.10.0 in `requirements.txt`, because the saved models only load with the same version.
- Text cleaning is shared: `clean()` and `url_text()` live in `src/textprep.py`, used by notebook 02 and the app.
  - It uses NLTK's Treebank tokenizer (the splitter inside `word_tokenize`), so the app needs no `punkt` download.
  - Checked: identical output on all 1,327 pages.
- The SVM has no probability. Its decision value is squeezed through a sigmoid and shown as a "scam score", not a probability.
- The Fake bank sites tab drops crt.sh rows that are company names, not web addresses (same fix as notebook 04 on 18 Dec).
- The app never fetches a website. CSV text is escaped before it goes into HTML, and scam domains are shown as plain text, never as links.
- Pushes to `origin main` only happen after Shikhar says yes. Commits are made with Shikhar as author.

### Seen while testing, to improve next (Shikhar: improve the UI and the model after the first build)
- The tuned model treats "sbi", "otp", "kyc" and "customer" as safe words, because the official Indian bank pages use them.
- The address model scores the real `onlinesbi.sbi` at 0.55 (leaning fake) and gets only 62% of the 24 game cards right.
- Idea: train on the 71 confirmed fake Indian-brand domains and add the red flags as model features.
- UI polish after Shikhar tries it: radar blips, and the phone layout for the QR game.
