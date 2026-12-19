# Scam Link Radar dashboard. Run from the repo folder:  streamlit run app/app.py
# Six tabs in a glass sidebar, two themes (Black glass / White), Apple-style motion.
# The app only reads local files (data/, models/, results/ or app/snapshot/). It never fetches a website.
import pandas as pd
import streamlit as st

import components as ui
import data
from tabs import bank, check, feed, game, models, team

st.set_page_config(page_title="Scam Link Radar", page_icon="◎", layout="wide", initial_sidebar_state="expanded")

# ---- tabs in the prototype's order: key -> (icon, label, page function) ----
TABS = {
    "team": ("◎", "Project and team", team.render),
    "feed": ("⚡", "Scam feed", feed.render),
    "check": ("⌕", "Check a link", check.render),
    "bank": ("⛨", "Fake bank sites", bank.render),
    "models": ("▥", "Model results", models.render),
    "game": ("⚔", "Human vs Machine", None),  # game needs the theme colours, called below
}

# ---- remember the tab and theme; ?tab=game (from the QR code) and ?theme=white also work ----
qp = st.query_params
if "tab" not in st.session_state:
    st.session_state.tab = qp.get("tab") if qp.get("tab") in TABS else "team"
if "theme" not in st.session_state:
    st.session_state.theme = qp.get("theme") if qp.get("theme") in ui.THEMES else "glass"


def go(tab):
    st.session_state.tab = tab
    st.query_params["tab"] = tab


def set_theme(t):
    st.session_state.theme = t


ui.inject_style(st.session_state.theme)

# ---- sidebar: logo, the 6 tabs, theme switch, data date ----
with st.sidebar:
    ui.html('<div class="logo"><div class="mini-radar"></div><div><b>Scam Link Radar</b><small>ABA group project</small></div></div>')
    for key, (icon, label, _) in TABS.items():
        st.button(f"{icon} {label}", key=f"nav_{key}", on_click=go, args=(key,), use_container_width=True,
                  type="primary" if st.session_state.tab == key else "secondary")
    ui.html('<div style="height:24px"></div>')
    c1, c2 = st.columns(2, gap="small")
    c1.button("Black glass", key="theme_glass", on_click=set_theme, args=("glass",), use_container_width=True,
              type="primary" if st.session_state.theme == "glass" else "secondary")
    c2.button("White", key="theme_white", on_click=set_theme, args=("white",), use_container_width=True,
              type="primary" if st.session_state.theme == "white" else "secondary")
    k = data.kpis()
    if k and k.get("last_fetch"):
        t = pd.Timestamp(k["last_fetch"]).tz_convert("Asia/Kolkata")
        ui.html(f'<div class="side-foot">Data updated {t.strftime("%d %b %Y, %I:%M %p").lstrip("0")}'
                f'{" · snapshot" if data.using_snapshot() else ""}</div>')

# ---- the chosen tab ----
tab = st.session_state.tab
if tab == "game":
    game.render(ui.THEMES[st.session_state.theme].replace("\n", " "))
else:
    TABS[tab][2]()
ui.motion()
