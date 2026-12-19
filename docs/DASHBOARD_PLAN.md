# Scam Link Radar dashboard: build plan and prompt

The design is the prototype that Shikhar approved: https://claude.ai/artifact/37C7D5iyVX9Srgj2yfbrT8.
Copy its look, layout, text and motion. Its source file is `docs/prototype/index.html` in this repo.
To use this plan, paste the "Prompt for Claude Code" section into Claude Code in VS Code, one phase at a time.

## Prompt for Claude Code

You are building the Streamlit dashboard for this repo. First read `CLAUDE.md`, `docs/PLAN.md` and this file.
Then open `docs/prototype/index.html` in a browser. It is the approved design, and the app must look and
behave like it. Work phase by phase. Commit after each phase, with Shikhar as the commit author. Explain each
change in plain words. Keep the code simple, and give every block a short comment.

### Hard rules (from CLAUDE.md)
- The app NEVER fetches or opens a website. It only reads local files: CSVs, models and images.
- It never renders HTML that came from a scam page. Any text taken from CSVs goes through
  `html.escape()` before it goes into our own HTML templates.
- Use only course algorithms: the models the notebooks already saved, plus cosine similarity.
- Never commit CSVs or .pkl files. Screenshots in `app/assets/game/` are fine to commit.

### Files the app reads (made by the notebooks)
| File | Made by | Used in |
|---|---|---|
| `data/pages.csv`, `data/pages_clean.csv` | 01, 02 | Scam feed, KPIs |
| `models/tuned_model.pkl` (pipeline on columns `clean`, `url_text`), `models/tuned_info.json` | 03b | Check a link, game |
| `models/url_model.pkl` | 04 | Check a link (address-only score), game |
| `results/tuning.csv`, `results/model_scores.csv`, `results/per_source.csv` | 03, 03b | Model results |
| `results/scam_clusters.csv`, `results/scam_pages_explored.csv` | 04 | Scam types, feed scam type |
| `results/new_domains_scored.csv`, `results/new_domains_by_registered.csv`, `results/explore_summary.json` | 04 | Fake bank sites |

If a file is missing, show a friendly empty state that names the notebook to run, for example
"Run notebook 04 to see fake bank sites". The app must never crash because of a missing file.

### App layout
```
app/
  app.py              # page config, theme CSS, sidebar, routes to the six tabs
  style.css           # all CSS: both themes, glass cards, Apple-style motion
  data.py             # cached loaders (st.cache_data / st.cache_resource) for every file above
  textprep.py         # the SAME clean() and url_text() as notebook 02 (move them into src/ and import them in both places)
  components.py       # HTML snippets: KPI card, pill, radar, gauge, word highlighter, browser frame
  tabs/team.py, feed.py, check.py, bank.py, models.py, game.py
  game_rounds.json    # the 20 rounds (see the game section)
  assets/game/*.png   # 10 official-site screenshots, page area only
```

### Look and motion (copy the prototype)
- Sidebar menu with 6 tabs, in this order: Project and team, Scam feed, Check a link, Fake bank sites,
  Model results, Human vs Machine. Use `st.sidebar` with buttons or `st.radio` styled as pills, and keep
  the current tab in `st.session_state`.
- Two themes with a switch at the bottom of the sidebar:
  - **Black glass:** pure black background, faint blue, red and green glow, and glass cards made with
    `backdrop-filter: blur(24px)`.
  - **White:** a #f3f5fa background with white cards.
  - Both themes share the same CSS variables. The switch sets a class on a wrapper div.
- Type: Inter for everything, with tight tracking (-0.03em on headings) and JetBrains Mono only for web
  addresses. Load both from Google Fonts with `st.markdown('<style>@import ...</style>')`.
- Colours: blue #0a84ff (dark theme) or #0071e3 (white theme), scam red #ff4d61, safe green #35e3a3,
  watch amber #ffb547.
- Apple-style motion, kept subtle and switched off under `prefers-reduced-motion`:
  - easing `cubic-bezier(.16,1,.3,1)`
  - cards rise in with a light blur, one after another
  - headline words slide up from behind a mask
  - numbers count up and bars grow
  - pill buttons and a slow drifting background light
- Hide Streamlit's default menu, footer and header padding with CSS.
- Pieces that need JavaScript (count-up numbers, radar, gauge, word reveal, the game) are rendered with
  `streamlit.components.v1.html(...)`, using our own templates filled with escaped data.

### Tab by tab
1. **Project and team**
   - Big title "Scam Link and Fake Bank Site Radar" with the one-line pitch and chips (course, pages
     collected, best F1, read from files).
   - Animated radar with a few blips taken from the newest scam rows.
   - Team grid of 9 equal cards in this order: Shikhar Nigam MBA/3066/11, Raj Sarania MBA/4055/11,
     Abhinav Karela MBA/3001/11, Vartul MBA/3077/11, Mohona Das MBA/3041/11, Stewart MBA/1078/11,
     Ewan MBA/4017/11, Manan Verma MBA/2044/11, Priyal Rathore MBA/3053/11.
   - No card is bigger than the others and there is no "lead" label.
2. **Scam feed (from our dataset only, no live download)**
   - KPIs: total pages, scam, safe, and new in the last run (count of rows from the latest `fetched_at`
     date).
   - Table of the 15 newest scam rows: time seen, web address (mono), source, scam type (cluster name from
     04), and model score (meter).
   - "Scam types in our dataset" bar list from `scam_clusters.csv`.
   - The status line shows the last `fetched_at`.
3. **Check a link**
   - A text box takes a web address or pasted page text, and a Check button runs it.
   - For an address alone, score it with `url_model.pkl`.
   - For text, also run `tuned_model.pkl` on `clean(text)` and `url_text(url)`.
   - LinearSVC has no probability, so map `decision_function` through a sigmoid and call the result a
     "scam score", not a probability. The other option is to wrap the model in `CalibratedClassifierCV`
     in 03b.
   - Show a ring gauge, a verdict pill (likely scam / watch / likely safe), and plain-word reasons:
     - brand name in the address but not an official domain (reuse the BRANDS dict and red-flag
       functions from notebook 04)
     - cheap ending
     - scam words
     - password, OTP or card fields in the text
   - **"Why did it say scam?"** Colour each word of the cleaned text by its SVM weight, taken from
     `coef_` and `get_feature_names_out()` of the pipeline: red pushes towards scam, green towards safe.
     Reveal the colours word by word.
4. **Fake bank sites**
   - KPIs from `explore_summary.json`: registered domains, likely fake, watch, and catch rate.
   - Table of registered domains with brand, red-flag chips and verdict pill.
   - "How many known fakes we catch" bars: URL only, red flags, both.
   - Note on the page: "A list for people to check, not a final answer".
5. **Model results**
   - KPIs: best F1, accuracy, precision, and official bank sites correct (from `per_source.csv`).
   - F1 bars for the 6 tuned models from `tuning.csv`, with the best one highlighted. Bars start at 0.
   - Confusion matrix with the real counts. Have 03b save `results/confusion_tuned.csv`, or compute it
     from the saved model on the test split.
   - Default-vs-tuned table, the K-means scam types and the PCA plot images from `results/`.
6. **Human vs Machine (class game)**
   - **Rounds and controls**
     - FINAL: use the 24 ready-made cards in `app/assets/game/cards.json` (10 real, 14 fake; image, url,
       answer, level, clue; see `docs/DASHBOARD_PLAN_game_cards.md`). Crop the card's own 52 px browser bar
       and draw our large address bar with the card's `url` (host in bold), as the prototype does.
     - (Older idea, replaced by the cards:) 20 rounds (10 real, 10 fake) in a fixed mixed order, stored in `game_rounds.json`.
     - Each round has: `ans`, `url` (the address shown in our drawn browser bar), `brand`, `img`
       (screenshot file, if any), page text for a redrawn round, and three clues, each with type (red or
       green), text and position (`addr`, or an x%/y% point on the image).
     - Fake rounds reuse the real screenshot. Only our drawn address is fake, the way phishing kits copy
       a page.
     - Timer of 12 s, +100 points plus a time bonus, a streak bonus, and −50 for a wrong answer.
     - Progress dots for the 20 rounds.
   - **After each vote**
     - A FAKE or REAL stamp lands on the page.
     - Numbered clue markers pop up on the image, each explained underneath.
   - **What the model votes**
     - The model's verdict is computed live: `url_model` on the shown address, plus `tuned_model` on the
       round's page text (for screenshot rounds, store a short text transcription of the visible page in
       the JSON).
   - **Multiplayer**
     - Players join by a QR code (made with the `qrcode` package) pointing at the app's URL with
       `?tab=game`.
     - Each player types a nickname when they join. Each phone keeps its score in `st.session_state`, and
       every answer (nickname, card, vote, right or wrong, points) goes to the shared file.
     - The projector shows a live top-10 leaderboard by nickname (decided Dec 19: leaderboard only, no
       Google Sheet). Results last for the session only.
     - Class votes are appended to a small shared file, `app/votes.json` (written with a file lock).
     - The presenter screen shows the live split ("58% said fake") and the scoreboard (class average
       against the model).
     - Add a presenter-only "Next round" control that moves everyone forward together, using a round
       number in the shared file, so phones follow the projector.
   - The "Five clues to spot a fake" cheat sheet stays on the right.

### Phases
1. Skeleton: the folders above, `style.css` with both themes, sidebar, empty tabs and theme switch. Check
   it looks like the prototype.
2. `data.py` and `textprep.py`: loaders with empty states. Move `clean` and `url_text` into `src/` and
   update notebook 02 to import them, so the app and the notebooks never drift apart.
3. Tabs 1, 2, 4 and 5 (read-only tabs).
4. Tab 3: Check a link, including the gauge and word highlighter.
5. Tab 6: the game in single-player mode, then the shared votes and QR code.
6. Offline snapshot mode: a script `app/make_snapshot.py` writes small, safe files (KPIs, tables, model
   results, 300 sample rows with text only) to `app/snapshot/`, so the app can run on Streamlit
   Community Cloud without the full CSVs. The models are small, so add a note in .gitignore allowing only
   `app/snapshot/*.pkl`. (Decision for Shikhar, because it changes the "never commit .pkl" rule.)
7. Deploy to Streamlit Community Cloud (free, works with a private GitHub repo) and test the QR game on
   2 phones.
8. Polish: check light and dark, a laptop and a projector, the keyboard, and reduced motion. Time the
   whole demo at under 5 minutes.

### Done when
- Every tab works with the real files, and shows a clear message when a file is missing.
- The game runs 20 rounds on a phone through the QR code, and the projector shows the live class split.
- No network calls happen anywhere in `app/` (check with a grep for `requests`, `urllib` and `http`).
