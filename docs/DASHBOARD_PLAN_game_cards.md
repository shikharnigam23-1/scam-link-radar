# Game cards and dashboard notes (companion to docs/DASHBOARD_PLAN.md)

This is the full plan for the Scam Link Radar dashboard. It collects every instruction Shikhar has given so far.
The prompt at the end can be pasted as is to build the app.

## 1. What it is
- A **Streamlit** app (`app/app.py`) for the Advanced Business Analytics project "Scam Link and Fake Bank Site Radar".
- It runs locally on the Mac and on Streamlit Community Cloud. It is for teaching only, not for commercial use.
- **Data comes only from our own dataset.** The app reads `data/pages_clean.csv`, `data/new_domains.csv`, the `results/` files and `models/`. It never calls a live feed and never visits a website.

## 2. Look and feel (Apple-style, subtle, premium)
- Light theme: white and `#f5f5f7` sections, near-black text `#1d1d1f`, one accent blue `#0071e3`, red `#d70015` only for scam, green `#1a7f37` only for safe.
- Type: SF Pro / Inter (`-apple-system` stack). Big, tight headlines (56-80 px, weight 600, letter-spacing -0.02em), short sub-lines in grey `#6e6e73`, plenty of white space.
- Motion: subtle and smooth only (0.6-0.9 s, `cubic-bezier(.2,.8,.2,1)`).
  - Sections fade and rise into view on scroll (IntersectionObserver).
  - KPI numbers count up the first time they appear.
  - A sticky, frosted-glass top bar (backdrop-filter blur) holds the tab names.
  - Charts draw in, and cards lift slightly on hover.
  - Turn the motion off when the system asks for reduced motion (`prefers-reduced-motion`).
- How it is built: custom CSS plus small HTML/JS blocks through `st.markdown(unsafe_allow_html=True)` and `streamlit.components.v1.html`. Charts use Plotly with the same palette, no gridline clutter and rounded hover labels.
- No Apple logos, product images or Apple text. Only the general style is borrowed.

## 3. Tabs
1. **Home / Overview.** A hero line ("Spot the scam before it spots you."), then KPI tiles that count up: scam pages, safe pages, confirmed fake domains, and best model F1 (0.941, tuned SVM). Below them, a short "how it works" strip in three steps: collect, learn, flag.
2. **Live Scam Feed (from our dataset only).**
   - Shows the latest rows of `pages_clean.csv` (label = scam) and `new_domains.csv`, newest `fetched_at` / `collected_at` first.
   - Columns: brand, domain (shown as plain text, never as a link), source, date and model verdict.
   - Filters for brand and source, plus a "last updated" stamp taken from the data.
   - The word "live" means "latest data we collected"; the tab says so in small print.
3. **Check a Link.**
   - The user pastes a URL. The saved `url_model.pkl` / `tuned_model.pkl` gives a scam probability, shown as a gauge.
   - It also lists red flags: brand word outside the real domain, cheap TLD, free host (web.app, github.io, pages.dev, vercel.app), long hyphenated name, typo distance to the real domain.
   - It only reads the text of the URL. Nothing is fetched.
4. **Fake Bank Sites.** Per-brand lookalike counts (`lookalikes_per_brand.png` redrawn in Plotly) and the table from `new_domains_by_registered.csv` (verdict, red flags, score), with a note on "brand's own servers".
5. **Model Results.**
   - Model × feature F1 heatmap, confusion matrix, per-source accuracy (official_india vs tranco) and tuned vs default scores.
   - The K-means scam types (`scam_clusters.csv`) as cards, and the PCA scatter.
6. **Game: Real or Fake?** See section 4.
7. **Team.** See section 5.
- Offline snapshot mode: if `data/` is missing, read a small bundled snapshot so the demo still works.

## 4. Game: Real or Fake?
- Cards come from `app/assets/game/cards.json` (24 cards: 10 real, 14 fake). Each card is a full browser-window image with its address bar, in `app/assets/game/cards/`.
- Every fake address comes from our dataset (`new_domains.csv` phishing_database rows, `pages_clean.csv` scam rows), put over the real site's screenshot. Some fakes also have a scam banner or pop-up. Others look exactly like the real page, so only the address gives them away (hard level). One real card (HDFC on `now.hdfc.bank.in`) looks suspicious but is real.
- Flow:
  - A start screen offers Easy, Medium, Hard or Mixed. Each round has 10 shuffled cards.
  - Each card has a 20-second ring timer and two big buttons: **Real** and **Fake**.
  - After each answer, the card flips. A highlight box zooms onto the address bar and the clue text explains why.
  - Streak counter and score: +10 for a right answer, +5 bonus with more than 10 s left, and 3 lives.
  - The end screen shows the score, the scam types missed, and the 5 golden rules: read the domain right to left; .gov.in, .bank.in and .sbi are protected; free hosts are never banks; urgency and rewards are tricks; never pay to receive.
- The images are static PNGs. No scam page is ever loaded.

## 5. Team tab
- Title: project name "Scam Link and Fake Bank Site Radar". Subtitle: "Advanced Business Analytics · MBA Term V".
- Every member gets the **same card style and size**. Nobody is marked as leader, and there are no special colours or badges.
- The list shows Shikhar's name first, then everyone else in this order:
  1. Shikhar Nigam, MBA/3066/11
  2. Raj Sarania, MBA/4055/11
  3. Abhinav Karela, MBA/3001/11
  4. Vartul, MBA/3077/11
  5. Mohona Das, MBA/3041/11
  6. Stewart, MBA/1078/11
  7. Ewan, MBA/4017/11
  8. Manan Verma, MBA/2044/11
  9. Priyal Rathore, MBA/3053/11
- Each card shows initials in a soft gradient circle, the name and the roll number. Cards fade in one after another.

## 6. Safety (never relax)
- Never render fetched HTML. Show text only.
- Never make scam domains clickable.
- Never load a scam URL in an iframe or image tag.

## 7. Files
- `app/app.py`: the main app and tab routing.
- `app/style.css`: the Apple-style theme.
- `app/components/`: the motion JS, the game and the team cards.
- `app/assets/game/`: the screenshots, the cards and `cards.json`.
- `app/make_game_cards.py`: rebuilds the cards.
- `requirements.txt`: add `plotly`.

---

## Build prompt (paste this to build the app)

> Build the Streamlit dashboard for my MBA project "Scam Link and Fake Bank Site Radar" in `app/app.py`, following `docs/DASHBOARD_PLAN.md` exactly. Read `CLAUDE.md` first and keep the code simple, with a short comment on every block.
> Use only my own data: `data/pages_clean.csv`, `data/new_domains.csv`, `results/*.csv|json|png` and the models in `models/`. Do not call any live API or website. The "Live Scam Feed" tab shows the newest rows from my dataset, sorted by date.
> Style it like Apple's website: white and light-grey sections, big tight headlines, SF Pro/Inter, one accent blue, red only for scam and green only for safe. Add subtle, premium motion: fade-and-rise on scroll, KPI count-up, a frosted sticky tab bar, charts that draw in, and gentle hover lift. Respect prefers-reduced-motion. Use custom CSS and `components.html`, and Plotly charts in the same palette. Use no Apple logos or images.
> Tabs: Home, Live Scam Feed, Check a Link, Fake Bank Sites, Model Results, Game (Real or Fake?), Team.
> Game: load `app/assets/game/cards.json` (24 browser-framed images, 10 real and 14 fake). Offer level select, 10 shuffled cards per round, a 20 s ring timer, and Real/Fake buttons. After each answer, flip the card, zoom onto the address bar and show the clue. Add a streak counter, lives and a score. End with the 5 golden rules.
> Team: project name at the top, then equal cards with nobody styled as leader. Shikhar Nigam (MBA/3066/11) first, then Raj Sarania (MBA/4055/11), Abhinav Karela (MBA/3001/11), Vartul (MBA/3077/11), Mohona Das (MBA/3041/11), Stewart (MBA/1078/11), Ewan (MBA/4017/11), Manan Verma (MBA/2044/11) and Priyal Rathore (MBA/3053/11).
> Safety: never render fetched HTML, never make scam domains clickable, never load a scam URL. Add an offline snapshot mode for when `data/` is missing. Add `plotly` to `requirements.txt`. Run it with `streamlit run app/app.py`, check every tab, and fix any errors.
