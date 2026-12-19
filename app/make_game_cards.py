# Builds the "Real or Fake?" game cards for the dashboard.
# Each card = an official site screenshot inside a browser window frame.
# Real cards show the official address. Fake cards show a scam address taken
# from our own dataset (data/new_domains.csv or data/pages_clean.csv), and some
# also get a typical scam element drawn on the page (an urgent banner that pushes
# the page down, or a pop-up over it).
# Output: app/assets/game/cards/<id>.png and app/assets/game/cards.json
# Run from the repo folder:  python3 app/make_game_cards.py

import json
import subprocess
import tempfile
from pathlib import Path

# Folders and the Chrome program used to render each card
REPO = Path(__file__).resolve().parent.parent
SHOTS = REPO / "app" / "assets" / "game"
OUT = SHOTS / "cards"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1366, 852          # card size: 52 px browser bar + 800 px page

# Every card: id, screenshot, address shown, answer, level, clue shown after
# the guess, where the fake address came from, and an optional scam element.
CARDS = [
    # ---------- REAL (official addresses) ----------
    dict(id="r_sbi", shot="sbi.png", url="https://www.onlinesbi.sbi/", answer="real", level="easy",
         clue="Official SBI site. The real address ends in .sbi, a domain only SBI can own."),
    dict(id="r_hdfc", shot="hdfc.png", url="https://now.hdfc.bank.in/", answer="real", level="hard",
         clue="Looks unusual, but it is real: .bank.in is the new RBI-only domain for Indian banks."),
    dict(id="r_icici", shot="icici.png", url="https://www.icicibank.com/", answer="real", level="easy",
         clue="Official ICICI Bank site: icicibank.com with nothing added before or after it."),
    dict(id="r_amazon", shot="amazon.png", url="https://www.amazon.in/", answer="real", level="easy",
         clue="Official Amazon India: the address is exactly amazon.in."),
    dict(id="r_incometax", shot="incometax.png", url="https://eportal.incometax.gov.in/iec/foservices/#/login",
         answer="real", level="medium",
         clue="Official e-Filing portal. Government sites end in .gov.in, and only the government can register them."),
    dict(id="r_irctc", shot="irctc.png", url="https://www.irctc.co.in/nget/train-search", answer="real", level="easy",
         clue="Official IRCTC: the domain is irctc.co.in and nothing else comes after it."),
    dict(id="r_indiapost", shot="indiapost.png", url="https://www.indiapost.gov.in/", answer="real", level="medium",
         clue="Official India Post. The page even warns about the fake links that copy it."),
    dict(id="r_flipkart", shot="flipkart.png", url="https://www.flipkart.com/", answer="real", level="easy",
         clue="Official Flipkart: the address is exactly flipkart.com."),
    dict(id="r_kotak", shot="kotak.png", url="https://www.kotak.com/en/home.html", answer="real", level="easy",
         clue="Official Kotak Mahindra Bank: kotak.com."),
    dict(id="r_paytm", shot="paytm.png", url="https://paytm.com/", answer="real", level="easy",
         clue="Official Paytm: the address is exactly paytm.com."),

    # ---------- FAKE (addresses from our dataset) ----------
    dict(id="f_sbi_sbindi", shot="sbi.png", url="https://sbindi.com/", answer="fake", level="hard",
         source="new_domains.csv (phishing_database)",
         clue="Identical page, wrong address: sbindi.com is not onlinesbi.sbi. The page alone cannot tell you."),
    dict(id="f_sbi_global", shot="sbi.png", url="https://sbiglobal.net/login/kyc-update", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         banner="Your YONO account will be blocked today. Update your KYC now to continue banking.",
         clue="An urgent KYC threat and a .net address. SBI never asks for KYC updates through a link."),
    dict(id="f_hdfc_pan", shot="hdfc.png", url="https://hdfc-pan-up-date2.web.app/", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         banner="PAN not linked! Your NetBanking will be suspended in 24 hours. Update PAN below.",
         clue="web.app is a free hosting service anyone can use. Banks do not run on it, and the PAN threat is a pressure trick."),
    dict(id="f_hdfc_online", shot="hdfc.png", url="https://hdfconline.co/netbanking/", answer="fake", level="hard",
         source="new_domains.csv (phishing_database)",
         clue="hdfconline.co sounds right, but HDFC uses hdfc.bank.in and hdfcbank.com. Watch for .co instead of .com."),
    dict(id="f_icici_typo", shot="icici.png", url="https://www.icicilbank.sbs/", answer="fake", level="hard",
         source="new_domains.csv (phishing_database)",
         clue="Look closely: icici-L-bank, plus the cheap .sbs ending. A one-letter typo is a classic trick."),
    dict(id="f_icici_reward", shot="icici.png", url="https://iciciphone.com/rewards", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         popup=("Congratulations! You have earned Rs 5,000 reward points",
                "Redeem before midnight. Enter your card number, expiry and CVV to credit points.",
                "Redeem now"),
         clue="Free reward + card number + CVV = scam. No bank asks for your CVV to give you points."),
    dict(id="f_indiapost_parcel", shot="indiapost.png", url="https://indiapost.gov.ypaypro.top/track", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         popup=("Your parcel is on hold",
                "The delivery address is incomplete. Pay Rs 25 redelivery fee within 12 hours or the parcel will be returned.",
                "Pay Rs 25 now"),
         clue="The address starts with indiapost.gov but the real domain is ypaypro.top. Read the end of the domain, not the start."),
    dict(id="f_indiapost_govin", shot="indiapost.png", url="https://indiapost.govin.life/", answer="fake", level="hard",
         source="new_domains.csv (phishing_database)",
         clue="govin.life is not gov.in. A missing dot changes everything: this domain is owned by anyone."),
    dict(id="f_irctc", shot="irctc.png", url="https://inter-irctc.co.in-records-employees.trailswag.ca/", answer="fake",
         level="medium", source="new_domains.csv (phishing_database)",
         clue="irctc.co.in appears inside the address, but the real domain is trailswag.ca, at the very end."),
    dict(id="f_paytm_bank", shot="paytm.png", url="https://internetbanking-paytmbank.com/", answer="fake", level="hard",
         source="new_domains.csv (phishing_database)",
         clue="Long hyphenated brand-word domains are a red flag. Paytm uses paytm.com only."),
    dict(id="f_paytm_cashback", shot="paytm.png", url="https://paytm.heka-karya.com/cashback", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         popup=("Cashback of Rs 2,999 is waiting",
                "Scan and pay Rs 1 to verify your UPI and receive the cashback instantly.",
                "Claim cashback"),
         clue="'Pay to receive' is always a scam. You never pay or enter a UPI PIN to receive money."),
    dict(id="f_kotak", shot="kotak.png", url="https://kotak111.github.io/", answer="fake", level="medium",
         source="new_domains.csv (phishing_database)",
         banner="Kotak811 alert: verify your account within 2 hours to avoid permanent closure.",
         clue="github.io is a free personal-page host. A bank would never host its site there."),
    dict(id="f_amazon_win", shot="amazon.png", url="https://amazon.discoveryloft.com/", answer="fake", level="easy",
         source="pages_clean.csv (scam label)",
         popup=("You are today's lucky winner!",
                "Answer 3 questions to win an iPhone 16 for just Rs 9 delivery charge.",
                "Claim my iPhone"),
         clue="Too good to be true, and the domain is discoveryloft.com, not amazon.in."),
    dict(id="f_amazon_ma", shot="amazon.png", url="https://ma-amazon.com/", answer="fake", level="hard",
         source="pages_clean.csv (scam label)",
         clue="Same page, but ma-amazon.com is not Amazon. A prefix and a hyphen make a brand-new domain."),
]


def frame_html(card, shot_uri):
    """Return the HTML for one card: browser bar + screenshot + optional scam element."""
    url = card["url"]
    scheme, rest = url.split("://", 1)
    host, _, path = rest.partition("/")
    banner = ""
    if card.get("banner"):
        banner = f"""<div class="banner"><span class="ic">!</span>{card['banner']}
                     <span class="btn">Update now</span></div>"""
    popup = ""
    if card.get("popup"):
        t, body, cta = card["popup"]
        popup = f"""<div class="dim"></div><div class="pop"><div class="x">&times;</div>
                    <div class="pt">{t}</div><div class="pb">{body}</div>
                    <div class="cta">{cta}</div></div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; margin: 0; }}
    body {{ width: {W}px; height: {H}px; overflow: hidden; background: #fff;
           font-family: -apple-system, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif; }}
    .bar {{ height: 52px; background: linear-gradient(#f3f3f5, #e9e9ec); border-bottom: 1px solid #d0d0d5;
            display: flex; align-items: center; padding: 0 18px; gap: 18px; }}
    .dots span {{ display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 7px; }}
    .nav {{ color: #9a9aa0; font-size: 20px; letter-spacing: 12px; }}
    .addr {{ flex: 1; max-width: 860px; margin: 0 auto; height: 32px; border-radius: 9px; background: #fff;
             border: 1px solid #d6d6db; display: flex; align-items: center; padding: 0 14px; gap: 9px;
             font-size: 15px; color: #1d1d1f; white-space: nowrap; overflow: hidden; }}
    .lock {{ width: 11px; height: 9px; background: #6e6e73; border-radius: 2px; position: relative; top: 2px; }}
    .lock:before {{ content: ''; position: absolute; left: 2px; top: -6px; width: 5px; height: 6px;
                   border: 1.5px solid #6e6e73; border-bottom: none; border-radius: 4px 4px 0 0; }}
    .dim1 {{ color: #8e8e93; }}
    .page {{ position: relative; width: {W}px; height: {H-52}px; overflow: hidden; }}
    .page img {{ width: 100%; height: {H-52}px; object-fit: cover; object-position: top center; display: block; }}
    .banner {{ position: relative; background: #c8102e; color: #fff;
               font-size: 16px; font-weight: 600; padding: 12px 24px; display: flex; align-items: center; gap: 12px;
               box-shadow: 0 2px 8px rgba(0,0,0,.25); }}
    .banner .ic {{ background: #fff; color: #c8102e; width: 22px; height: 22px; border-radius: 50%;
                   display: inline-flex; align-items: center; justify-content: center; font-weight: 800; }}
    .banner .btn {{ margin-left: auto; background: #ffd400; color: #111; padding: 6px 16px; border-radius: 4px; }}
    .dim {{ position: absolute; inset: 0; background: rgba(0,0,0,.45); }}
    .pop {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 470px;
            background: #fff; border-radius: 10px; padding: 30px 32px 26px; text-align: center;
            box-shadow: 0 20px 60px rgba(0,0,0,.4); }}
    .pop .x {{ position: absolute; right: 14px; top: 8px; font-size: 24px; color: #999; }}
    .pt {{ font-size: 22px; font-weight: 700; color: #111; margin-bottom: 12px; }}
    .pb {{ font-size: 15px; color: #444; line-height: 1.45; margin-bottom: 20px; }}
    .cta {{ display: inline-block; background: #e8590c; color: #fff; font-weight: 700; font-size: 16px;
            padding: 11px 34px; border-radius: 6px; }}
    .tag {{ position: absolute; right: 10px; bottom: 8px; font-size: 11px; color: rgba(0,0,0,.55);
            background: rgba(255,255,255,.8); padding: 3px 8px; border-radius: 4px; }}
    </style></head><body>
    <div class="bar">
      <div class="dots"><span style="background:#ff5f57"></span><span style="background:#febc2e"></span><span style="background:#28c840"></span></div>
      <div class="nav">&#8249;&#8250;</div>
      <div class="addr"><div class="lock"></div><span><span class="dim1">{scheme}://</span><b style="font-weight:600">{host}</b><span class="dim1">{'/' + path if path else ''}</span></span></div>
      <div style="width:90px"></div>
    </div>
    <div class="page">{banner}<img src="{shot_uri}">{popup}
      <div class="tag">Scam Link Radar &middot; training image</div></div>
    </body></html>"""


def render(card, tmp):
    """Write the card HTML to a temp file and screenshot it with headless Chrome."""
    html = Path(tmp) / f"{card['id']}.html"
    html.write_text(frame_html(card, (SHOTS / card["shot"]).as_uri()))
    out = OUT / f"{card['id']}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={W},{H}", "--allow-file-access-from-files",
                    f"--user-data-dir={tmp}/profile", f"--screenshot={out}", html.as_uri()],
                   check=True, capture_output=True, timeout=60)
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for c in CARDS:
            print("made", render(c, tmp).name)
    # Save the answer key the dashboard reads (image path, url, answer, clue, level, source)
    key = [{**{k: v for k, v in c.items() if k not in ("banner", "popup")},
            "image": f"assets/game/cards/{c['id']}.png",
            "scam_element": "banner" if c.get("banner") else "popup" if c.get("popup") else "none"}
           for c in CARDS]
    (SHOTS / "cards.json").write_text(json.dumps(key, indent=2))
    print(len(CARDS), "cards,", sum(c["answer"] == "fake" for c in CARDS), "fake")
