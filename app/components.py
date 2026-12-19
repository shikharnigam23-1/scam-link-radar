# Small HTML building blocks used by the tabs (KPI card, pills, bars, radar, gauge ...),
# the theme colours, and a tiny script that adds the count-up numbers.
# All data put into these templates must already be escaped with data.esc().
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

APP = Path(__file__).resolve().parent

# ---- the two themes (same variable names, different values) ----
THEMES = {
    "glass": """--bg:#000;--ink:#eef2ff;--mute:#8d97b5;--faint:#5b6585;
      --glass:rgba(255,255,255,.045);--glass-2:rgba(255,255,255,.075);--edge:rgba(255,255,255,.11);--edge-hi:rgba(255,255,255,.22);
      --card-bg:linear-gradient(155deg,rgba(255,255,255,.07),rgba(255,255,255,.02) 55%);
      --blue:#0a84ff;--blue-2:#2997ff;--red:#ff4d61;--green:#35e3a3;--amber:#ffb547;
      --track:rgba(255,255,255,.08);--field:rgba(0,0,0,.55);--shadow:0 20px 60px rgba(0,0,0,.6);--shadow-hi:0 24px 60px rgba(0,0,0,.45);
      --glow-a:rgba(47,107,255,.32);--glow-b:rgba(255,77,97,.16);--glow-c:rgba(53,227,163,.10);--sweep:rgba(89,163,255,.45);""",
    "white": """--bg:#f3f5fa;--ink:#0b1430;--mute:#5a6684;--faint:#9aa3ba;
      --glass:rgba(255,255,255,.82);--glass-2:#fff;--edge:rgba(11,20,48,.08);--edge-hi:rgba(11,20,48,.16);
      --card-bg:rgba(255,255,255,.82);
      --blue:#0071e3;--blue-2:#0077ed;--red:#e3384c;--green:#0f9e6a;--amber:#c97a06;
      --track:#e6eaf2;--field:#fff;--shadow:0 12px 34px rgba(11,20,48,.08);--shadow-hi:0 18px 40px rgba(11,20,48,.12);
      --glow-a:rgba(31,91,255,.10);--glow-b:rgba(227,56,76,.06);--glow-c:rgba(15,158,106,.05);--sweep:rgba(31,91,255,.30);""",
}
FONTS = ("@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800"
         "&family=JetBrains+Mono:wght@400;500&display=swap');")


def inject_style(theme):
    """Fonts + theme colours + style.css, added once per page run."""
    css = (APP / "style.css").read_text()
    st.markdown(f"<style>{FONTS}:root{{{THEMES[theme]}}}{css}</style>", unsafe_allow_html=True)


def motion():
    """Count-up for numbers marked data-count (the rest of the motion is pure CSS).
    Runs inside a 0-height frame and works on the page around it."""
    components.html("""<script>
    const doc = window.parent.document;
    const reduce = window.parent.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function run(){
      doc.querySelectorAll('[data-count]:not([data-done])').forEach(el=>{
        el.dataset.done = 1;
        const end=+el.dataset.count, dec=+(el.dataset.dec||0), pre=el.dataset.pre||'', post=el.dataset.post||'';
        const fmt=v=>pre+(dec?v.toFixed(dec):Math.round(v).toLocaleString('en-IN'))+post;
        if(reduce){el.textContent=fmt(end);return;}
        const t0=performance.now(), D=1100;
        (function f(t){const p=Math.min(1,(t-t0)/D), e=1-Math.pow(1-p,3); el.textContent=fmt(end*e); if(p<1) requestAnimationFrame(f);})(t0);
      });
    }
    run(); new MutationObserver(run).observe(doc.body,{childList:true,subtree:true});
    </script>""", height=0)


def html(block):
    """Render one of our HTML blocks."""
    st.markdown(block, unsafe_allow_html=True)


def topbar(title, status, crumb="Scam Link Radar"):
    html(f'<div class="topbar"><div><div class="crumb">{crumb}</div><h1>{title}</h1></div><div class="status">{status}</div></div>')


def kpi(label, value, icon, tone="", colour="", dec=0, pre="", post="", n=0):
    """A KPI card whose number counts up. tone = icon colour (r/g/a), colour = number colour class."""
    shown = f"{pre}{value:,.{dec}f}{post}" if isinstance(value, (int, float)) else str(value)
    count = f'data-count="{value}" data-dec="{dec}" data-pre="{pre}" data-post="{post}"' if isinstance(value, (int, float)) else ""
    return (f'<div class="card kpi" style="--n:{n}"><div><div class="t">{label}</div>'
            f'<div class="n {colour}" {count}>{shown}</div></div><div class="ic {tone}">{icon}</div></div>')


def kpi_row(items):
    return '<div class="grid kpis">' + "".join(kpi(*it[:3], **(it[3] if len(it) > 3 else {}), n=i) for i, it in enumerate(items)) + "</div>"


def pill(verdict):
    """Coloured verdict pill: red for fake/scam, amber for watch, green for safe/own servers."""
    v = verdict.lower()
    cls = "p-r" if ("fake" in v or "scam" in v) else "p-a" if "watch" in v else "p-g"
    return f'<span class="pill {cls}">{verdict}</span>'


def meter(score):
    """Small score bar + number (red > 0.8, amber > 0.5, else green)."""
    if score is None or score != score:
        return '<span class="sub">n/a</span>'
    col = "var(--red)" if score > .8 else "var(--amber)" if score > .5 else "var(--green)"
    return (f'<div class="score"><span class="meter"><i style="width:{score * 100:.0f}%;background:{col}"></i></span>'
            f'{score:.2f}</div>')


def bar_rows(rows, maxv=None, fmt="{:.0f}", hot_first=False, klass=""):
    """Horizontal bars: rows = [(label, value)]. Bars always start at 0."""
    maxv = maxv or max((v for _, v in rows), default=1) or 1
    out = []
    for i, (lab, v) in enumerate(rows):
        cls = "hot" if (hot_first and i == 0) else klass
        out.append(f'<div class="row"><span>{lab}</span><div class="bar"><i class="{cls}" style="width:{v / maxv * 100:.1f}%"></i></div>'
                   f'<span>{fmt.format(v)}</span></div>')
    return '<div class="rows">' + "".join(out) + "</div>"


def empty(msg):
    return f'<div class="empty">{msg}</div>'


def gauge(score):
    """Ring gauge for a 0-1 scam score."""
    off = 477.5 * (1 - score)
    col = "var(--red)" if score > .5 else "var(--amber)" if score > .3 else "var(--green)"
    return (f'<div class="gauge"><svg width="180" height="180" viewBox="0 0 180 180">'
            f'<circle cx="90" cy="90" r="76" fill="none" stroke="var(--track)" stroke-width="14"/>'
            f'<circle class="arc" style="--off:{off:.1f}" cx="90" cy="90" r="76" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round"/></svg>'
            f'<div class="val"><div><b data-count="{round(score * 100)}" data-post="%">{round(score * 100)}%</b><small>scam score</small></div></div></div>')
