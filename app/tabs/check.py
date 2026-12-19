# Tab 3: Check a link. Scores a web address (and optional page text) with the saved models.
# Nothing is fetched: we only read the address and the text the user pastes.
import streamlit as st

import components as ui
import data

EXAMPLE_URL = "https://sbi-kyc-update-now.online/login"
EXAMPLE_TEXT = ("Dear customer, your SBI account will be blocked today. Please update your KYC and verify with the OTP "
                "sent to your mobile. Enter your password to continue.")


def colour_words(pairs):
    """Colour each cleaned word by its SVM weight: red pushes to scam, green pushes to safe."""
    if not pairs:
        return ui.empty("Paste page text to see which words pushed the decision.")
    top = max(abs(w) for _, w in pairs) or 1
    out = []
    for k, (word, w) in enumerate(pairs[:80]):
        s = w / top
        c = (f"color-mix(in srgb,var(--red) {round(s * 60)}%,transparent)" if s > 0.05 else
             f"color-mix(in srgb,var(--green) {round(-s * 55)}%,transparent)" if s < -0.05 else "transparent")
        out.append(f'<span class="w" style="--c:{c};--k:{k}" title="weight {w:+.2f}">{data.esc(word)}</span>')
    return '<p class="hl">' + " ".join(out) + "</p>"


def render():
    info = data.jsonfile("tuned_info.json", "models") or {}
    ui.topbar("Check a link", f"Model live: tuned {data.esc(info.get('model', 'SVM'))}")
    ui.html('<div class="card"><h3>Paste a link or the page text</h3><div class="sub">We read the text and the web address. '
            'Nothing is opened, fetched or shown as a web page.</div></div>')
    with st.form("check"):
        url = st.text_input("Web address", value=st.session_state.get("chk_url", EXAMPLE_URL))
        text = st.text_area("Page text (optional)", value=st.session_state.get("chk_text", EXAMPLE_TEXT), height=90)
        go = st.form_submit_button("Check")
    if go:
        st.session_state.chk_url, st.session_state.chk_text = url, text
    url, text = st.session_state.get("chk_url", EXAMPLE_URL), st.session_state.get("chk_text", EXAMPLE_TEXT)

    if not data.models_ok():
        ui.html(ui.empty("Models not found. Run notebooks 03b and 04 (or make the snapshot)."))
        return

    # scores: web address model always; text model when there is page text
    url_s = float(data.url_scores([url])[0]) if url.strip() else None
    txt_s = data.text_score(text, url) if text.strip() else None
    score = txt_s if txt_s is not None else url_s
    if score is None:
        ui.html(ui.empty("Type a web address or paste some page text."))
        return
    bad, good = data.reasons(url, text)
    verdict = "Likely scam" if score > .5 else "Watch" if score > .3 else "Likely safe"
    items = "".join(f"<li>{data.esc(r)}</li>" for r in bad) + "".join(f'<li class="good">{data.esc(g)}</li>' for g in good)
    items = items or '<li class="good">No red flags in the address</li>'
    leg = []
    if txt_s is not None:
        leg.append(f'<span>Text + address model <b class="{"red" if txt_s > .5 else "green"}">{txt_s:.2f}</b></span>')
    if url_s is not None:
        leg.append(f'<span>Web address model <b class="{"red" if url_s > .5 else "green"}">{url_s:.2f}</b></span>')
    key = abs(hash((url, text))) % 10**8  # a new key restarts the animations for each check
    ui.html(f"""<div class="grid halves" style="margin-top:18px" id="c{key}">
      <div class="card" style="--n:1"><div class="verdict">{ui.gauge(score)}
        <div>{ui.pill(verdict).replace('class="pill', 'style="font-size:13px;padding:5px 14px" class="pill')}
          <ul class="reasons">{items}</ul><div class="legend">{''.join(leg)}</div>
          <div class="note">Scam score = the SVM's distance from its line, squeezed to 0-1. It is not a probability.</div></div></div></div>
      <div class="card" style="--n:2"><h3>Why did it say scam?</h3><div class="sub">Each word is coloured by how much it pushed the SVM's decision</div>
        {colour_words(data.word_weights(text)) if text.strip() else ui.empty("Paste page text to see the word colours.")}
        <div class="legend"><span><i style="background:color-mix(in srgb,var(--red) 55%,transparent)"></i>pushes to scam</span>
        <span><i style="background:color-mix(in srgb,var(--green) 45%,transparent)"></i>pushes to safe</span></div></div></div>""")
