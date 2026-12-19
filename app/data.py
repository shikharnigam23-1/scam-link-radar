# Loads every file the dashboard needs, and scores links with the saved models.
# Reads only local files. If the full data/ and models/ folders are missing (for example on
# Streamlit Cloud), it falls back to the small bundle in app/snapshot/ made by make_snapshot.py.
import html
import json
import os
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

# ---- folders ----
APP = Path(__file__).resolve().parent
REPO = APP.parent
DATA, MODELS, RESULTS = REPO / "data", REPO / "models", REPO / "results"
SNAP = APP / "snapshot"
GAME = APP / "assets" / "game"
FORCE_SNAPSHOT = os.environ.get("SNAPSHOT") == "1"   # SNAPSHOT=1 streamlit run app/app.py tests the Cloud version

# NLTK word lists bundled in the snapshot (stopwords + wordnet), so nothing is downloaded
if (SNAP / "nltk_data").exists():
    import nltk
    nltk.data.path.insert(0, str(SNAP / "nltk_data"))
sys.path.insert(0, str(REPO))
from src.textprep import clean, url_text  # noqa: E402  (shared with notebook 02)

esc = html.escape  # every piece of CSV text goes through this before it enters our HTML

# Short names for the K-means scam types (cluster number -> name), read from their top words
CLUSTER_NAMES = {0: "Roblox", 1: "Site builder", 2: "Report abuse", 3: "Case lookup",
                 4: "Netflix and crypto", 5: "Social media", 6: "GitBook crypto", 7: "Generic login"}


def find(name, folder):
    """Path of a file in the full folder, else in the snapshot, else None."""
    for p in ((SNAP / name,) if FORCE_SNAPSHOT else (folder / name, SNAP / name)):
        if p.exists():
            return p
    return None


def using_snapshot():
    """True when the app runs on the bundled snapshot instead of the full files."""
    return FORCE_SNAPSHOT or not (DATA / "pages.csv").exists()


@st.cache_data(show_spinner=False)
def csv(name, folder_name="results"):
    """Read a CSV by name from data/ or results/ (or the snapshot). None if missing."""
    p = find(name, {"data": DATA, "results": RESULTS}[folder_name])
    return pd.read_csv(p) if p else None


@st.cache_data(show_spinner=False)
def jsonfile(name, folder_name="results"):
    """Read a JSON file from results/ or models/ (or the snapshot). None if missing."""
    p = find(name, {"results": RESULTS, "models": MODELS}[folder_name])
    return json.loads(p.read_text()) if p else None


def image(name):
    """Path of a results/ figure (or its snapshot copy), or None."""
    return find(name, RESULTS)


# ---------------- dataset numbers ----------------
@st.cache_data(show_spinner=False)
def kpis():
    """Pages collected, scam, safe, new in the last run, last fetch time."""
    snap = SNAP / "kpis.json"
    if using_snapshot():
        return json.loads(snap.read_text()) if snap.exists() else None
    p = pd.read_csv(DATA / "pages.csv", usecols=["label", "fetched_at"])
    t = pd.to_datetime(p["fetched_at"], errors="coerce", utc=True)
    last_day = t.dt.date.max()
    return {"pages": int(len(p)), "scam": int((p["label"] == "scam").sum()),
            "safe": int((p["label"] == "safe").sum()),
            "new_last_run": int((t.dt.date == last_day).sum()),
            "last_fetch": t.max().isoformat() if t.notna().any() else ""}


@st.cache_data(show_spinner=False)
def feed(n=15):
    """Newest scam rows: time seen, web address, source, scam type, model score."""
    if using_snapshot():
        f = csv("feed.csv")
        return None if f is None else f.head(n)
    p = pd.read_csv(DATA / "pages.csv", usecols=["url", "source", "fetched_at", "label"])
    p = p[p["label"] == "scam"].copy()
    p["t"] = pd.to_datetime(p["fetched_at"], errors="coerce", utc=True)
    p = p.sort_values("t", ascending=False).drop_duplicates("url")
    expl = csv("scam_pages_explored.csv")
    if expl is not None:
        p = p.merge(expl[["url", "cluster"]], on="url", how="left")
    else:
        p["cluster"] = np.nan
    p["type"] = p["cluster"].map(lambda c: CLUSTER_NAMES.get(int(c), f"Type {int(c)}") if pd.notna(c) else "Not grouped")
    p["score"] = url_scores(p["url"].tolist()) if models_ok() else np.nan
    return p[["t", "url", "source", "type", "score"]].head(n)


# ---------------- models ----------------
@st.cache_resource(show_spinner=False)
def load_models():
    """tuned_model (page text + URL pipeline), url_model + url_vectorizer (address only)."""
    out = {}
    for key, name in [("tuned", "tuned_model.pkl"), ("url", "url_model.pkl"), ("url_vec", "url_vectorizer.pkl")]:
        p = find(name, MODELS)
        out[key] = joblib.load(p) if p else None
    return out


def models_ok():
    m = load_models()
    return m["url"] is not None and m["url_vec"] is not None


def squash(x):
    """LinearSVC gives a distance from the line, not a probability. A sigmoid maps it to 0-1:
    we call it a 'scam score' (above 0.5 = scam side)."""
    return 1 / (1 + np.exp(-np.asarray(x, dtype=float)))


def url_scores(urls):
    """Address-only scam score for a list of links (same 'netloc + path' text as notebook 02)."""
    m = load_models()
    X = m["url_vec"].transform([url_text(u if "://" in str(u) else "http://" + str(u)) for u in urls])
    return squash(m["url"].decision_function(X))


def text_score(text, url=""):
    """Scam score of the tuned model (page text + web address), or None if it is not available."""
    m = load_models()
    if m["tuned"] is None:
        return None
    X = pd.DataFrame({"clean": [" ".join(clean(text))], "url_text": [url_text(url) if url else ""]})
    return float(squash(m["tuned"].decision_function(X))[0])


def word_weights(text):
    """Each cleaned word with its SVM weight from the tuned model's text part (+ = scam, - = safe)."""
    m = load_models()
    pipe = m["tuned"]
    if pipe is None:
        return []
    feats = pipe.named_steps["features"]
    names = feats.get_feature_names_out()
    coef = pipe.named_steps["model"].coef_.ravel()
    w = {n.split("__", 1)[1]: c for n, c in zip(names, coef) if n.startswith("text__")}
    words = clean(text)
    return [(t, float(w.get(t, 0.0))) for t in words]


@st.cache_data(show_spinner=False)
def confusion():
    """Confusion matrix of the tuned model on the test split: computed from the saved model, or the snapshot copy."""
    snap = SNAP / "confusion.json"
    if using_snapshot() or load_models()["tuned"] is None:
        return json.loads(snap.read_text()) if snap.exists() else None
    pages = pd.read_csv(DATA / "pages_clean.csv", usecols=["url", "clean", "y", "split"])
    test = pages[pages["split"] == "test"].copy()
    test["clean"] = test["clean"].fillna("")
    test["url_text"] = test["url"].apply(url_text)
    pred = load_models()["tuned"].predict(test[["clean", "url_text"]])
    y = test["y"].values
    return {"tp": int(((y == 1) & (pred == 1)).sum()), "fn": int(((y == 1) & (pred == 0)).sum()),
            "fp": int(((y == 0) & (pred == 1)).sum()), "tn": int(((y == 0) & (pred == 0)).sum())}


# ---------------- red flags (same rules as notebook 04) ----------------
BRANDS = {
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "sbi", "sbicard.com", "sbilife.co.in", "sbimf.com"],
    "yono": ["sbi.co.in", "onlinesbi.sbi", "sbi"],
    "hdfc": ["hdfcbank.com", "hdfc.com", "hdfclife.com", "hdfcergo.com", "hdfcfund.com", "hdfcsec.com", "hdfccredila.com", "hdfcpension.com"],
    "icici": ["icicibank.com", "icicidirect.com", "iciciprulife.com", "icicilombard.com"],
    "axisbank": ["axisbank.com", "axisbank.co.in"],
    "kotak": ["kotak.com", "kotak811.com", "kotaksecurities.com", "kotakmf.com", "kotaklife.com"],
    "paytm": ["paytm.com", "paytm.in", "paytmbank.com", "paytmmoney.com"],
    "phonepe": ["phonepe.com"],
    "indiapost": ["indiapost.gov.in", "ippbonline.com"],
    "irctc": ["irctc.co.in", "irctc.com"],
    "amazon": ["amazon.in", "amazon.com"],
    "flipkart": ["flipkart.com"],
    "incometax": ["incometax.gov.in"],
}
RISKY_TLD = ("top", "xyz", "cfd", "sbs", "cyou", "life", "cc", "online", "site", "shop", "live", "click", "icu",
             "buzz", "vip", "info", "club", "fun", "rest", "monster", "lol", "work", "pw", "tk", "ml", "ga", "cf", "gq")
FREE_HOSTS = ("web.app", "pages.dev", "vercel.app", "github.io", "000webhostapp.com", "azurewebsites.net", "appspot.com",
              "netlify.app", "firebaseapp.com", "glitch.me", "weebly.com", "wixsite.com", "blogspot.com", "herokuapp.com",
              "onrender.com", "wuaze.com", "rf.gd", "a2hosted.com", "ewp.live", "workers.dev", "r2.dev", "webflow.io")
OFFICIAL_ENDINGS = (".bank.in", ".gov.in", ".nic.in")
SCAM_WORDS = ("kyc", "pan", "update", "verify", "login", "reward", "benefit", "bonus", "earning", "recruit", "refund",
              "otp", "secure", "support", "care", "alert", "netbanking", "internetbanking", "apply", "offer", "gift",
              "points", "redeem", "aadhaar", "card", "block", "claim")
FIELD_WORDS = ("password", "otp", "pin", "cvv", "card number", "expiry", "aadhaar")


def registered_domain(d):
    """The part a person actually buys: 'a.b.api-hdfclife.com' -> 'api-hdfclife.com'."""
    p = d.split(".")
    for host in FREE_HOSTS:
        if d.endswith("." + host):
            return d[: -len(host) - 1].split(".")[-1] + "." + host
    if len(p) >= 3 and len(p[-1]) == 2 and p[-2] in {"co", "com", "gov", "nic", "org", "net", "ac", "bank", "edu"}:
        return ".".join(p[-3:])
    return ".".join(p[-2:])


def reasons(url, text=""):
    """Plain-word red flags for a link (and its page text, if given). Returns (list of reasons, list of good signs)."""
    host = url_text(url if "://" in url else "http://" + url).split("/")[0].removeprefix("www.")
    bad, good = [], []
    brand = next((b for b in BRANDS if b in host.replace("-", "")), None)
    official = host.endswith(OFFICIAL_ENDINGS) or (brand and any(host == r or host.endswith("." + r) for r in BRANDS[brand]))
    if brand and not official:
        bad.append(f"Uses the name {brand.upper()}, but it is not an official {brand.upper()} address")
    if official:
        good.append("The address is an official domain")
    if host and host.rsplit(".", 1)[-1] in RISKY_TLD:
        bad.append(f"Cheap ending .{host.rsplit('.', 1)[-1]}")
    if host.endswith(FREE_HOSTS):
        bad.append("Hosted on a free website service anyone can use")
    if re.search(r"\.(gov|com|co)\.", host) and not host.endswith((".gov.in", ".co.in")):
        bad.append("A fake ending in the middle: the real owner is the last part")
    words = [w for w in SCAM_WORDS if w in host]
    if words and not official:
        bad.append("Scam words in the address: " + ", ".join(words[:3]))
    if host.count("-") >= 2 or sum(c.isdigit() for c in host) >= 3:
        bad.append("Messy name with many dashes or digits")
    low = text.lower()
    asks = [f for f in FIELD_WORDS if f in low]
    if asks:
        bad.append("The page asks for " + ", ".join(asks[:3]))
    return bad, good


# ---------------- game cards ----------------
@st.cache_data(show_spinner=False)
def cards():
    """The 24 Real-or-Fake cards (answer key from make_game_cards.py) with the URL model's own vote."""
    p = GAME / "cards.json"
    if not p.exists():
        return []
    cs = json.loads(p.read_text())
    if models_ok():
        for c, s in zip(cs, url_scores([c["url"] for c in cs])):
            c["model"] = round(float(s), 3)
    return cs
