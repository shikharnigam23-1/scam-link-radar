# Tab 6: Human vs Machine. Players judge 24 website cards as real or fake, on their phones via a QR code.
# Answers go to a shared file (votes.py); the projector shows the live class split and a nickname leaderboard.
import os
import socket
from urllib.parse import urlparse
from pathlib import Path

import qrcode
import qrcode.image.svg
import streamlit as st
import streamlit.components.v1 as components

import components as ui
import data
import votes

# The game card is a small component (app/assets/game/index.html) that talks back to Python
_card = components.declare_component("game_card", path=str(data.GAME))

TIPS = [("⌂", "Check the address", "Real SBI is onlinesbi.sbi, not sbi-kyc.online"),
        ("⏱", "Rush and fear", "\"Blocked today\", \"within 24 hours\""),
        ("✱", "Asks for OTP, PIN or card", "Real banks never ask on a web page"),
        ("🎁", "Too good to be true", "iPhone for ₹9, surprise refunds"),
        ("⇢", "Read the address from the right", "The owner is the last part of the name, just before the first /")]


def lan_ip():
    """This laptop's address on the Wi-Fi (e.g. 10.206.60.144). Opening a UDP socket sends no data;
    it only asks the computer which network card it would use."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return None


def app_url():
    """The address the QR code sends phones to. In order:
    1. the presenter box or an APP_URL setting (manual override),
    2. public_url in Streamlit secrets (optional),
    3. the address this page was opened at: on Streamlit Cloud that is the public link,
    4. on the laptop, 'localhost' only works on the laptop itself, so it is swapped for its Wi-Fi address."""
    url = st.session_state.get("app_url_override") or os.environ.get("APP_URL")
    if not url:
        try:
            url = st.secrets.get("public_url")
        except Exception:      # no secrets file: that's fine
            url = None
    if not url:
        try:
            url = st.context.url
        except Exception:
            url = "http://localhost:8501/"
    p = urlparse(url if "://" in url else "http://" + url)
    if p.hostname in ("localhost", "127.0.0.1", "::1", "0.0.0.0") and lan_ip():
        p = p._replace(netloc=f"{lan_ip()}:{p.port or 8501}")
    return f"{p.scheme}://{p.netloc}/?tab=game"


def qr_svg(url):
    """QR code for the game link, drawn as SVG (no image library needed)."""
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1)
    return img.to_string(encoding="unicode")


def model_right(card):
    return card.get("model") is not None and ((card["model"] > .5) == (card["answer"] == "fake"))


def side_panel(cards, mode, rnd):
    """Right column: class vs model, this round's split, leaderboard, tips and QR. Refreshes every 3 s."""
    state = votes.read()
    by_id = {c["id"]: c for c in cards}
    seen = {a["card"] for a in state["answers"]}
    acc = votes.class_accuracy()
    m_cards = [by_id[i] for i in seen if i in by_id] or cards
    m_acc = sum(model_right(c) for c in m_cards) / len(m_cards) if m_cards else 0
    players = len({a["nick"] for a in state["answers"]} | set(state["players"]))
    # live split: the current class card, or the last card anyone answered
    cur = cards[rnd % len(cards)]["id"] if mode == "class" else (state["answers"][-1]["card"] if state["answers"] else None)
    split_html = ""
    if cur:
        f, r = votes.split(cur)
        if f + r:
            pf = round(f / (f + r) * 100)
            split_html = (f'<div class="sub" style="margin-top:14px">How the class voted on this card ({f + r} answer{"s" if f + r != 1 else ""})</div>'
                          f'<div class="splitbar"><i class="sf" style="width:{pf}%"></i><i class="sr" style="width:{100 - pf}%"></i></div>'
                          f'<div class="splitlbl"><span class="red">{pf}% said fake</span><span class="green">{100 - pf}% said real</span></div>')
    lb = votes.leaderboard(10)
    lb_html = ("".join(f'<li style="--r:{i}"><b class="rk">{i + 1}</b><span>{data.esc(n)}</span><span class="pt">{p:,} pts · {ok}/{tot}</span></li>'
                       for i, (n, p, ok, tot) in enumerate(lb)) if lb else '<li style="--r:0"><b class="rk">–</b><span class="sub">No answers yet</span><span></span></li>')
    ui.html(f"""<div class="grid still" style="align-content:start">
      <div class="card" style="--n:1"><h3>Class vs model</h3><div class="sub">{players} player{'s' if players != 1 else ''}, {len(state['answers'])} answer{'s' if len(state['answers']) != 1 else ''} so far</div>
        <div class="vs"><div><b class="blue">{'–' if acc is None else f'{acc * 100:.0f}%'}</b><small>Class</small></div><span class="x">vs</span>
        <div><b class="red">{m_acc * 100:.0f}%</b><small>Address model</small></div></div>{split_html}</div>
      <div class="card" style="--n:2"><h3>Leaderboard</h3><div class="sub">Top 10 by points. Resets with the class session.</div><ul class="lb">{lb_html}</ul></div>
      <div class="card" style="--n:3"><h3>Five clues to spot a fake</h3><ul class="tips">
        {''.join(f'<li><i>{i}</i><div><b>{t}</b><span>{d}</span></div></li>' for i, t, d in TIPS)}</ul></div>
      <div class="card qrbox" style="--n:4">{qr_svg(app_url())}<div><h3>Scan to play</h3>
        <div class="sub">Opens this game on your phone. No sign-in needed.</div><div class="mono sub" style="margin-top:6px;word-break:break-all">{data.esc(app_url())}</div></div></div>
    </div>""")


def presenter_controls(cards, state):
    """Only on the projector (?presenter=1): class mode on/off, next/previous card, reset."""
    with st.expander("Presenter controls", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        on = c1.toggle("Class mode", value=state["class_on"], help="Phones follow your card instead of playing alone")
        if on != state["class_on"]:
            votes.set_round(class_on=on)
            st.rerun()
        if c2.button("◀ Previous", type="secondary", use_container_width=True):
            votes.set_round(max(0, state["round"] - 1))
            st.rerun()
        if c3.button("Next card ▶", use_container_width=True):
            votes.set_round(state["round"] + 1)
            st.rerun()
        if c4.button("Reset class", type="secondary", use_container_width=True):
            votes.reset()
            st.rerun()
        st.text_input("Address for the QR code (leave empty to use this laptop's Wi-Fi address, or paste the Streamlit Cloud link)",
                      key="app_url_override", placeholder="empty = this laptop's Wi-Fi address")
        st.caption(f"Card {state['round'] % len(cards) + 1} of {len(cards)} · class mode {'on' if state['class_on'] else 'off'}")


def handle(value, nick):
    """Save one answer that came back from the card."""
    if not value or st.session_state.get("last_seq") == (value.get("mode"), value.get("seq"), value.get("id")):
        return
    st.session_state.last_seq = (value.get("mode"), value.get("seq"), value.get("id"))
    votes.add_answer(nick, value["id"], value["vote"], value["ok"], value["points"], value["mode"])


def render(theme_vars):
    cards = data.cards()
    ui.topbar("Human vs Machine", f"{len(votes.read()['players'])} joined")
    if not cards:
        ui.html(ui.empty("No game cards. Run app/make_game_cards.py."))
        return
    for c in cards:
        c["image"] = "cards/" + Path(c["image"]).name   # path inside the component folder

    presenter = st.query_params.get("presenter") == "1"
    state = votes.read()
    if presenter:
        presenter_controls(cards, state)
        st.session_state.setdefault("nick", "Presenter")   # the projector shows the card but its answers are not saved

    # join with a nickname (the leaderboard shows it)
    if "nick" not in st.session_state:
        ui.html('<div class="card" style="--n:0"><h3>Join the game</h3><div class="sub">Type a nickname. It appears on the class leaderboard '
                'for this session only.</div></div>')
        with st.form("join"):
            nick = st.text_input("Nickname", max_chars=16, placeholder="e.g. Riya")
            if st.form_submit_button("Join game") and nick.strip():
                st.session_state.nick = votes.join(nick)
                st.rerun()
        return

    left, right = st.columns([1.35, 1], gap="medium")

    # the card: in class mode it checks every 2 s for the presenter's next card
    @st.fragment(run_every=2 if state["class_on"] else None)
    def play():
        s = votes.read()
        mode = "class" if s["class_on"] else "solo"
        val = _card(cards=cards, mode=mode, round=s["round"], nick=st.session_state.nick,
                    theme_vars=theme_vars, key=f"card_{mode}", default=None)
        if not presenter:
            handle(val, st.session_state.nick)

    # the right column refreshes every 3 s so the split and leaderboard stay live
    @st.fragment(run_every=3)
    def side():
        s = votes.read()
        side_panel(cards, "class" if s["class_on"] else "solo", s["round"])

    with left:
        play()
    with right:
        side()
