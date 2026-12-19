# Tab 4: Fake bank sites. New lookalike domains from certificate logs (crt.sh), scored in notebook 04.
import components as ui
import data

FLAG_NAMES = {"cheap_ending": "cheap ending", "free_hosting": "free hosting", "brand_borrowed": "brand borrowed",
              "scam_word": "scam word", "fake_ending": "fake ending", "messy_name": "messy name"}


def render():
    ui.topbar("Fake bank sites", "crt.sh and Phishing.Database")
    ex = data.jsonfile("explore_summary.json")
    reg = data.csv("new_domains_by_registered.csv")
    scored = data.csv("new_domains_scored.csv")
    if ex is None or reg is None:
        ui.html(ui.empty("Run notebook 04 to see fake bank sites."))
        return

    # crt.sh sometimes gives a company name ("hdfc life insurance company ltd"), not a web address: drop those
    # (notebook 04 now does this too; this keeps older result files clean)
    reg = reg[reg["reg_domain"].astype(str).str.contains(".", regex=False) & ~reg["reg_domain"].astype(str).str.contains(" ")]
    watch = int((reg["verdict"] == "watch").sum())
    ui.html(ui.kpi_row([
        ("New lookalike domains", len(reg), "⌖"),
        ("Likely fake", int((reg["verdict"] == "likely fake").sum()), "!", {"tone": "r", "colour": "red"}),
        ("Watch list", watch, "◔", {"tone": "a", "colour": "amber"}),
        ("Known fakes caught", round(ex["catch_combined"] * 100), "✓", {"tone": "g", "colour": "green", "post": "%"}),
    ]))

    # red-flag chips per registered domain: take the flags of its subdomains from the scored file
    flags_by_reg = {}
    if scored is not None:
        for reg_d, grp in scored[scored["source"] == "crtsh"].groupby("reg_domain"):
            flags_by_reg[reg_d] = [nm for col, nm in FLAG_NAMES.items() if col in grp and grp[col].astype(bool).any()]
    order = {"likely fake": 0, "brand's own servers? (check)": 1, "watch": 2}
    reg = reg.assign(o=reg["verdict"].map(order).fillna(3)).sort_values(["o", "red_flags", "url_scam_score"], ascending=[True, False, False])
    rows = []
    for i, r in enumerate(reg.head(14).itertuples()):
        fl = flags_by_reg.get(r.reg_domain, [])
        chips = "".join(f'<span class="flag">{f}</span>' for f in fl) or '<span class="sub">none</span>'
        verdict = "Bank's own servers?" if "own servers" in r.verdict else r.verdict.capitalize()
        rows.append(f'<tr style="--r:{i}"><td class="mono urlcell" title="{data.esc(r.example)}">{data.esc(r.reg_domain)}</td>'
                    f'<td>{data.esc(str(r.brand).upper())}</td><td><div class="flags">{chips}</div></td><td>{ui.pill(verdict)}</td></tr>')
    table = ('<table><thead><tr><th>Registered domain</th><th>Copies</th><th>Red flags</th><th>Verdict</th></tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table>')

    funnel = ui.bar_rows([("Web address model", ex["catch_url_only"] * 100), ("Red flags", ex["catch_red_flags"] * 100)],
                         maxv=100, fmt="{:.0f}%")
    funnel += ui.bar_rows([("Both together", ex["catch_combined"] * 100)], maxv=100, fmt="{:.0f}%", klass="ok")
    ui.html(f"""<div class="grid two" style="margin-top:18px">
      <div class="card" style="--n:4"><h3>New domains that copy Indian banks</h3>
        <div class="sub">From certificate logs (crt.sh), {int(reg['names'].sum())} names grouped into {len(reg)} registered domains.
        A list for people to check, not a final answer.</div>{table}</div>
      <div class="card" style="--n:5"><h3>How many known fakes we catch</h3>
        <div class="sub">{int(ex['confirmed_fake_domains'])} confirmed fake Indian-brand domains (Phishing.Database)</div>
        <div style="margin-top:14px">{funnel}</div>
        <div class="note">Adding simple red flags more than doubles the catch rate. The red flags were picked by
        reading these fakes, so this rate is optimistic.</div></div></div>""")
