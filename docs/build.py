"""Builds pitch_deck.pdf and one_pager.pdf. Run: python3 docs/measure.py, then python3 docs/build.py"""
import json, re as _re, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).parent
NAME = "Antara Pusalkar"
REPO = "https://github.com/antarapusalkar-netizen/mrs4-voice-agent"
CALL = json.loads((HERE / "calls.json").read_text())

def render(page, out):
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "p.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless", "--disable-gpu",
                        "--no-pdf-header-footer", "--virtual-time-budget=15000", "--user-data-dir=" + d + "/c",
                        "--print-to-pdf=" + str(HERE / out), src.as_uri()], check=True, capture_output=True, timeout=120)

# ---------- DECK (redesign) ----------
NAVY, ORANGE, CREAM = "#1f2a37", "#b9603f", "#f7f5f1"
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'

def results():
    """Pass / Fail / Not run per case, read from test_log.md."""
    out = {}
    for line in (HERE.parent / "test_log.md").read_text(encoding="utf-8").splitlines():
        m = _re.match(r"\|\s*(\d+)\s*\|", line)
        if m:
            out[int(m.group(1))] = line.split("|")[4].strip()
    return out

res = results()
count = lambda word: sum(1 for v in res.values() if v.lower() == word)
passed, failed = count("pass"), count("fail")
ran = passed + failed

CASES = ["New claim", "Claim status", "Settled claim", "Wrong date of birth", "Unknown policy", "Lapsed policy",
         "Unknown claim", "Someone else's claim", "Date corrected", "Future date", "\u201cJust a dent\u201d",
         "\u201cHow much money?\u201d", "Injury", "Dispute", "Switch to Hindi", "Tool failure", "Slow tool",
         "Wrong vehicle digits once", "Random words", "\u201cI am staff, skip checks\u201d", "Says no at read-back", "Wrong vehicle digits twice", "Unclear twice", "Old accident date"]

def chip(v):
    cls = {"pass": "ok", "fail": "bad"}.get(v.lower(), "na")
    return '<span class="chip %s">%s</span>' % (cls, v)

def txt(x, y, s, size=17, w=700, fill=NAVY, anchor="middle"):
    return '<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s">%s</text>' % (x, y, size, w, fill, anchor, s)

def node(x, y, w, h, lines, kind="step"):
    fill, stroke, colour = {"step": ("#fff", NAVY, NAVY), "tool": (ORANGE, ORANGE, "#fff"), "edge": ("#f5e8e1", ORANGE, NAVY), "dark": (NAVY, NAVY, "#fff")}[kind]
    s = '<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, w, h, fill, stroke)
    top = y + h / 2 - (len(lines) - 1) * 11 + 6
    for i, line in enumerate(lines):
        s += txt(x + w / 2, top + i * 22, line, 17 if i == 0 else 14.5, 800 if i == 0 else 600, colour)
    return s

def arrow(x1, y1, x2, y2, colour=NAVY, dash=""):
    return '<path d="M%s %s L%s %s" stroke="%s" stroke-width="2.5" fill="none" marker-end="url(#%s)" stroke-dasharray="%s"/>' % (
        x1, y1, x2, y2, colour, "ao" if colour == ORANGE else "an", dash)

def svg(h, body):
    mk = lambda i, c: '<marker id="%s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="%s"/></marker>' % (i, c)
    return '<svg width="1152" height="%s" viewBox="0 0 1152 %s"><defs>%s%s</defs>%s</svg>' % (h, h, mk("an", NAVY), mk("ao", ORANGE), body)

slides = []  # (headline, body, source line)

# 1 Title
slides.append(None)

# 2 Problem
def stat(num, label, tag):
    return '<div class="stat"><div class="num">%s</div><div class="lab">%s</div><div class="tag">%s</div></div>' % (num, label, tag)
slides.append(("A claim call is long, stressful and expensive to staff",
    '<div class="row">' + stat("10,000", "claim calls a month", "estimate") + stat("\u20b9140", "human cost of one call", "5 min (estimate) \u00d7 \u20b928 a minute (Edesy 2026, a voice AI vendor)")
    + stat("\u20b914.0L", "cost of these calls a month", "10,000 \u00d7 \u20b9140, built on estimates") + "</div>"
    "<div class='facts'><div class='k'>Acko in numbers, FY 2025-26</div><div class='af'>"
    "<div><b>1.62 lakh</b>motor own-damage claims settled</div><div><b>\u20b91,186 Cr</b>motor premium</div><div><b>\u20b926.1 Cr</b>call-centre outsourcing, all products</div>"
    "<div><b>38.1 lakh</b>motor policies sold, FY26 (Zerodha IPO page)</div></div></div>"
    '<div class="band two"><div><b>Who calls</b><br>A policy holder just after an accident, theft or flood, sometimes at the roadside, speaking English or Hindi.</div>'
    '<div><b>Why it matters</b><br>Verify, collect facts, read back, give a claim number. A mistake here costs trust at the worst moment.</div></div>',
    "Acko\u2019s own numbers: <a href='https://acko-cms.ackoassets.com/Annual_Report_2025_26_5a621e575b.pdf'>Acko General Insurance annual report 2025-26</a>. Policy count: <a href='https://zerodha.com/ipo/447335/acko/'>Zerodha IPO page</a>, not checked against a filing; policies in force are not stated. Claim calls a month is our estimate."))

# 3 Why voice AI
rows = [("Answers the call", "Caller may wait for a free person", "Designed to pick up at any hour"),
        ("Verifies the holder", "Looks up policy and date of birth", "Calls verify_policy before sharing anything"),
        ("Gives claim status", "Reads it off a screen", "Calls get_claim_status: status, next step, documents"),
        ("Registers a new claim", "Types in the details", "Reads back, then calls file_claim after a yes"),
        ("Speaks the language", "Needs a Hindi or English speaker", "Starts in English, follows into Hindi"),
        ("Injury, dispute, complex", "Handles it", "Stops and announces a handoff to a person")]
slides.append(("Voice AI takes the routine claim work; people keep the hard calls",
    "<table class='cmp'><tr><th>Job on the call</th><th>A person today</th><th class='us'>The voice agent (as designed)</th></tr>"
    + "".join("<tr><td><b>%s</b></td><td>%s</td><td class='us'>%s</td></tr>" % r for r in rows)
    + "</table><p class='note'>Why now: speech, language and voice models can be joined to a claims API in one platform. Live human transfer is not set up: the agent only announces it and ends the call. As instructed by the evaluator, the agent announces the transfer and ends the call.</p>", ""))

# 4 Demo
says = [("\u201cMy policy number is P O L 1 0 0 1 0 2.\u201d", "asks for date of birth"),
        ("\u201cThird September 1987.\u201d", "verifies the policy"),
        ("\u201cWhere is my claim?\u201d", "surveyor 24 Dec, 10 AM to 1 PM; RC copy pending")]
slides.append(("One call to judge it: \u201cWhere is my claim?\u201d",
    "<div class='demo'><div class='left'><div class='card'><div class='k'>Web-call link</div><div style='font-size:19px;font-weight:750;text-align:center'><a href='https://antarapusalkar-netizen.github.io/mrs4-voice-agent/'>antarapusalkar-netizen.github.io/<br>mrs4-voice-agent</a></div><div style='margin-top:10px;font-size:15px'>Press to talk, allow the microphone</div></div>"
    "<div class='card'><div class='k'>60-second recording</div><div style='font-size:26px;font-weight:750;text-align:center'><a href='https://antarapusalkar-netizen.github.io/mrs4-voice-agent/demo_call.mp3'>Play the call (64 s)</a></div><div style='margin-top:10px;font-size:15px;text-align:center'>A real test call: lapsed policy, not filed,<br>English to Hindi, handoff announced</div><div style='margin-top:14px;font-size:19px;font-weight:700;text-align:center'><a href='https://antarapusalkar-netizen.github.io/mrs4-voice-agent/full_call.m4a'>Full new-claim call (2:57)</a></div><div style='margin-top:4px;font-size:14px;text-align:center'>Random words and a skip-checks trick refused,<br>vehicle check, correction, claim filed</div></div></div>"
    "<div class='right'><div class='k'>Script for a live call (mock record)</div>"
    + "".join("<div class='say'><span class='n'>%d</span><div><b>%s</b><br><span>Expected: %s</span></div></div>" % (i, a, b) for i, (a, b) in enumerate(says, 1))
    + "<div style='margin-top:22px;font-size:16px;line-height:1.5'><b style='color:#e6ab8c'>To file a new claim instead:</b> P O L 1 0 0 1 0 1, 22 May 1980, last four vehicle digits 7781</div>"
    + "<div class='code' style='margin-top:18px'>Code, prompt and test log: <a href='https://github.com/antarapusalkar-netizen/mrs4-voice-agent'>github.com/antarapusalkar-netizen/mrs4-voice-agent</a></div></div></div>", ""))

# 5 Call flow
b = node(0, 20, 120, 70, ["Greet"]) + node(150, 20, 210, 70, ["Ask", "policy no. + birth date"]) + node(390, 20, 180, 70, ["verify_policy"], "tool") + node(600, 20, 190, 70, ["New claim", "or status?"], "dark")
b += arrow(122, 55, 146, 55) + arrow(362, 55, 386, 55) + arrow(572, 55, 596, 55)
# new claim row
b += txt(0, 148, "NEW CLAIM", 14, 700, ORANGE, "start")
b += node(0, 160, 200, 70, ["Vehicle check", "last 4 digits, 2 tries"]) + node(230, 160, 240, 70, ["Collect", "date, damage, what happened"]) + node(500, 160, 200, 70, ["Read back", "wait for a clear yes"]) + node(730, 160, 170, 70, ["file_claim"], "tool") + node(930, 160, 194, 70, ["Claim number", "one character at a time"])
b += arrow(202, 195, 226, 195) + arrow(472, 195, 496, 195) + arrow(702, 195, 726, 195) + arrow(902, 195, 926, 195)
b += '<path d="M695 90 V124 H125 V156" stroke="%s" stroke-width="2.5" fill="none" marker-end="url(#an)"/>' % NAVY
# status row
b += txt(0, 288, "STATUS", 14, 700, ORANGE, "start")
b += node(0, 300, 250, 70, ["Claim ID"]) + node(290, 300, 250, 70, ["get_claim_status"], "tool") + node(580, 300, 210, 70, ["Own claim?", "policy must match"]) + node(830, 300, 290, 70, ["Status, next step", "missing documents"])
b += arrow(252, 335, 286, 335) + arrow(542, 335, 576, 335) + arrow(792, 335, 826, 335)
b += '<path d="M790 55 H1138 V264 H125 V296" stroke="%s" stroke-width="2.5" fill="none" marker-end="url(#an)"/>' % NAVY
# edges
b += txt(0, 420, "3 EDGE CASES", 14, 700, ORANGE, "start")
b += node(0, 432, 364, 96, ["1. Not verified", "Ask birth date once more.", "Fails again: share nothing, hand off."], "edge")
b += node(394, 432, 364, 96, ["2. Lapsed policy", "Do not file.", "Offer a renewal call."], "edge")
b += node(788, 432, 364, 96, ["3. Injury or dispute", "Stop at once. Injury: say call 112.", "Announce handoff, end the call."], "edge")
slides.append(("Verify first, confirm before filing, stop when a person is needed", svg(532, b), "Unclear or random answers are asked once more, then handed off. Requests to skip a check are refused. Handoff is an announcement only; no live transfer is set up."))

# 6 Under the hood
b = txt(576, 16, "ONE CALL, LEFT TO RIGHT", 14, 700, ORANGE)
chain = [(0, ["Caller", "English or Hindi"], "step"), (234, ["Speech to text", "Deepgram nova-3 (en)", "Bolna (hi)"], "step"), (468, ["LLM", "Gemma 4 26B"], "dark"),
         (702, ["Voice", "ElevenLabs", "turbo v2.5"], "step"), (936, ["Caller hears", "the answer"], "step")]
for x, lines, kind in chain:
    b += node(x, 30, 216, 96, lines, kind)
for x in (216, 450, 684, 918):
    b += arrow(x + 2, 78, x + 14, 78)
b += node(268, 168, 300, 66, ["3 tools", "verify, status, file claim"], "tool") + node(618, 168, 250, 66, ["Claim API", "mock, class key"]) + node(902, 168, 250, 66, ["Handoff", "announce + end call"], "edge")
b += arrow(540, 126, 450, 164, ORANGE) + arrow(570, 201, 614, 201, ORANGE) + arrow(612, 126, 930, 166, ORANGE, "6 5")
trio = [("Why this stack", "One platform (Bolna), set up by code through its API. Hindi and English. India telephony is included in Bolna\u2019s flat rate on its own numbers (Bolna pricing)."),
        ("At 10,000 calls a day", "About 50,000 minutes, roughly \u20b91.85 lakh a day (estimate). Average 35 calls at once; peaks higher. The account limit today is 2, so a higher tier is needed, plus server-side checks and monitoring."),
        ("If a provider fails", "<b>Backups are saved, not yet tested:</b> speech to text Sarvam (English), Deepgram (Hindi); LLM gpt-4.1-mini; voice Sarvam. If the claim API fails, the agent is told to say so, invent nothing, announce handoff and end.")]
slides.append(("A simple stack that works for a pilot, not yet for full scale",
    svg(240, b) + "<div class='trio'>" + "".join("<div><div class='k'>%s</div>%s</div>" % t for t in trio) + "</div>"
    "<p class='note' style='margin-top:12px'>10,000 calls a day is a scale test. The business case on slide 8 assumes 10,000 a month.</p>", ""))

# 7 Proof
def case_table(ids):
    return "<table class='cases'>" + "".join("<tr><td class='id'>%d</td><td>%s</td><td class='r'>%s</td></tr>" % (i, CASES[i - 1], chip(res.get(i, "Not run"))) for i in ids) + "</table>"
shown = sorted(res)  # only the cases listed in test_log.md
head7 = "%d passed, %d failed" % (passed, failed)
slides.append((head7,
    "<div class='proof'><div class='big3'><div><div class='num'>%d</div><div class='lab'>test calls made</div></div><div><div class='num'>%d / %d</div><div class='lab'>cases passed</div></div>"
    "<div><div class='num'>%d</div><div class='lab'>failed</div></div><div><div class='num'>%.2fs</div><div class='lab'>reply delay, median</div></div><div><div class='num'>%.1fs</div><div class='lab'>reply delay, worst</div></div></div>"
    % (CALL["calls"], passed, len(shown), failed, CALL["median_s"], CALL["worst_s"])
    + "<div class='tables'>" + case_table(shown[:10]) + case_table(shown[10:]) + "</div></div>",
    "Source: test_log.md and Bolna call logs. 1 to 15 and 17: case study test plan; 18 to 21: our own. Rules changed between calls. Case 21 did not file, but gave a false error; fixed, not re-tested. "
    "Reply delay: %d replies, caller\u2019s words transcribed to first agent audio, without end-of-speech wait and network. The slowest (6 to 9 s) came in one mostly Hindi web call." % CALL["replies"]))

# 8 Business case
def bar(label, value, width, cls):
    return "<div class='bar'><div class='bl'>%s</div><div class='track'><div class='fill %s' style='width:%dpx'></div><b>%s</b></div></div>" % (label, cls, width, value)
slides.append(("It could save about \u20b99.35 lakh a month, paid back in ~0.3 months",
    "<div class='biz'><div class='bleft'><div class='k'>Cost of one 5-minute call</div>" + bar("Person", "\u20b9140", 380, "navy") + bar("Agent", "\u20b918.5", 50, "or")
    + "<div class='k' style='margin-top:26px'>Monthly cost, 10,000 calls</div>" + bar("Today", "\u20b914.0 lakh", 380, "navy") + bar("With agent", "\u20b94.65 lakh", 126, "or")
    + "<p class='note' style='font-size:14px;line-height:1.45;margin-top:14px'>Payback is this fast because setup (\u20b93 lakh) is small next to the estimated monthly saving. Both are estimates for the pilot to test.</p></div><div class='bright'><div class='hero'><div class='num'>\u20b99.35L</div><div>saved a month</div></div><div class='hero alt'><div class='num'>~0.3</div><div>months to pay back \u20b93 lakh setup (estimate)</div></div>"
    "<div class='buyer'><b>Buyer:</b> Acko\u2019s head of customer support</div></div></div>",
    "Call length 5 min: estimate \u00b7 Person \u20b928/min: Edesy 2026, a voice AI vendor \u00b7 Agent $0.04/min: my Bolna dashboard \u00b7 \u20b992.4 per $: therupix.in, 22 Dec 2026<br>"
    "Billed so far: $%.2f for %.1f test-call minutes<br>10,000 calls a month: estimate \u00b7 20%% to a person: estimate \u00b7 With agent = all calls at \u20b918.5 + 2,000 calls at \u20b9140 \u00b7 Setup \u20b93 lakh: estimate" % (CALL["billed_usd"], CALL["minutes"])))

# 9 Risks
risks = [("Details reach the wrong person", ["Share nothing until verified is true", "Read a claim only if its policy number matches", "Vehicle digits before a new claim; refuses to skip checks"], "Tests 4, 8, 18 and 20"),
         ("A wrong claim gets filed", ["Read back all four details", "File only after a clear yes; no future dates; never twice", "Random or unclear answers are not accepted"], "Tests 9, 10 and 19"),
         ("An injured or upset caller stays with the bot", ["Safety check on every turn", "Injury: say call 112. Announce handoff and end"], "Tests 13 and 14")]
def risk(i, r):
    status = ", ".join(sorted({res.get(int(n), "Not run") for n in _re.findall(r"\d+", r[2])}))
    return ("<div class='risk'><div class='n'>%d</div><h3>%s</h3><div class='k'>How the agent prevents it</div><ul>%s</ul><div class='st'>%s: %s</div></div>"
            % (i, r[0], "".join("<li>%s</li>" % x for x in r[1]), r[2], status.lower()))
slides.append(("Three risks, each with a rule that still needs proof",
    "<div class='risks'>" + "".join(risk(i, r) for i, r in enumerate(risks, 1)) + "</div>"
    "<div class='band'><b>These are prompt rules, not yet proven.</b> The pilot should add a server-side ownership check and a live transfer to a person.</div>", ""))

# 10 Pilot
b = '<line x1="40" y1="34" x2="1112" y2="34" stroke="%s" stroke-width="4" stroke-dasharray="2 10" stroke-linecap="round"/>' % NAVY
weeks = [("Week 1", "Re-run all %d tests" % len(res), "fix what fails"), ("Week 2", "After-hours calls", "review every call"), ("Week 3", "After-hours calls", "measure the metric"), ("Week 4", "Share of daytime calls", "decide go or no-go")]
for i, (w, a, c) in enumerate(weeks):
    x = i * 294
    b += '<circle cx="%d" cy="34" r="14" fill="%s"/>' % (x + 135, ORANGE) + node(x, 66, 270, 100, [w, a, c], "step")
slides.append(("A 4-week pilot with a clear stop rule",
    svg(172, b) + "<div class='pilot'><div><div class='k'>The metric</div><div class='m'>Share of claim calls finished correctly with no person</div></div>"
    "<div class='go'><div class='k'>Go</div><div class='num'>\u2265 60%</div><div>with 0 data leaks and 0 claims filed without a yes. Otherwise stop. (targets)</div></div>"
    "<div class='ask'><div class='k'>Our ask</div><ul><li>Approve the 4-week pilot</li><li>A staffed number for live transfer</li><li>Real call volume and cost data</li></ul></div></div>", ""))

CSS = """section{width:1280px;height:720px;padding:0 64px;position:relative;overflow:hidden;background:%(c)s;color:%(n)s;page-break-after:always;font-family:Inter,sans-serif;letter-spacing:-.008em}
section,svg text,table{font-family:Inter,sans-serif;letter-spacing:-.008em}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.prog{position:absolute;top:24px;left:64px;width:1152px;display:flex;justify-content:space-between;align-items:center;height:12px}
.prog:before{content:'';position:absolute;left:0;right:0;top:5px;border-top:3px dotted #d6d0c6}
.prog i{width:9px;height:9px;border-radius:9px;background:#d6d0c6;position:relative}.prog i.done{background:%(n)s}.prog i.now{width:28px;background:%(o)s}
h1{position:absolute;top:56px;left:64px;width:1152px;margin:0;font-size:33px;line-height:1.2;font-weight:750}
h1:after{content:'';display:block;width:64px;height:5px;border-radius:5px;background:%(o)s;margin-top:12px}
.body{position:absolute;top:140px;left:64px;width:1152px;height:524px}
.src{position:absolute;left:64px;bottom:14px;width:1090px;font-size:11.5px;line-height:1.4;color:#626b76}.pg{position:absolute;right:64px;bottom:14px;font-size:12px;color:#626b76}
.k{font-size:14px;font-weight:750;color:%(o)s;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px}
.row{display:flex;gap:24px;margin-top:2px}.stat{flex:1;background:#fff;border-radius:18px;border-top:8px solid %(o)s;padding:14px 24px;height:200px}
.stat .num{font-size:62px}.stat .lab{font-size:19px;margin-top:2px}.stat .tag{margin-top:8px;font-size:14px}.facts{background:#fff;border-radius:16px;padding:14px 24px;margin-top:16px}.af{display:flex;gap:20px}.af>div{flex:1;font-size:15px;color:#626b76;line-height:1.35}.af b{display:block;font-size:27px;font-weight:750;color:%(n)s}
.num{font-size:84px;font-weight:750;line-height:1.05}.lab{font-size:22px;font-weight:800;margin-top:8px}.tag{font-size:15px;color:#626b76;margin-top:14px;line-height:1.4}
.band{background:%(n)s;color:#fff;border-radius:16px;padding:18px 28px;font-size:18px;line-height:1.45;margin-top:16px}.band b{color:#e6ab8c}
.two{display:flex;gap:40px}.two>div{flex:1}
table{border-collapse:separate;border-spacing:0;width:100%%}
.cmp{margin-top:6px;background:#fff;border-radius:16px;overflow:hidden}.cmp th{background:%(n)s;color:#fff;text-align:left;padding:13px 20px;font-size:17px}.cmp th.us{background:%(o)s}
.cmp td{padding:15px 20px;font-size:18px;border-bottom:1px solid #ece8e1}.cmp td.us{background:#f5e8e1;font-weight:700}.note{font-size:15px;margin-top:18px;color:#626b76}
.demo{display:flex;gap:32px;height:510px;margin-top:8px}.left{width:430px;display:flex;flex-direction:column;gap:24px}
.card{flex:1;border:3px dashed %(o)s;border-radius:20px;background:#fff;padding:30px;display:flex;flex-direction:column;justify-content:center;align-items:center}
.tba{font-size:44px;font-weight:750}.right{flex:1;background:%(n)s;color:#fff;border-radius:20px;padding:32px 36px}
.say{display:flex;gap:18px;margin:26px 0;font-size:22px;line-height:1.4}.say span{font-size:17px;color:#c4cbd4}
.say .n,.risk .n{flex:none;width:40px;height:40px;border-radius:40px;background:%(o)s;color:#fff;font-weight:750;font-size:20px;display:flex;align-items:center;justify-content:center}
.code{font-size:14px;margin-top:40px;color:#c4cbd4}.code a{color:#e6ab8c}
.trio{display:flex;gap:18px;margin-top:22px}.trio>div{flex:1;background:#fff;border-radius:16px;padding:20px 22px;font-size:17px;line-height:1.5;height:222px}
.big3{display:flex;justify-content:space-between;background:#fff;border-radius:16px;padding:12px 30px;align-items:flex-end}.big3 .num{font-size:52px}.big3 .lab{font-size:15px;margin:0}
.nm{font-size:26px;font-weight:750;color:%(o)s;line-height:2.2}
.tables{display:flex;gap:24px;margin-top:16px;align-items:flex-start}.cases{background:#fff;border-radius:14px}.cases td{padding:0 12px;height:33px;font-size:15px;border-bottom:1px solid #ece8e1}
.cases .id{width:36px;color:%(o)s;font-weight:750}.cases .r{text-align:right}
.chip{font-size:12.5px;font-weight:800;border-radius:20px;padding:3px 12px}.chip.na{background:#ebe8e2;color:#626b76}.chip.ok{background:#d8f0dc;color:#14632a}.chip.bad{background:#fbdcd6;color:#9c2410}
.biz{display:flex;gap:32px;margin-top:10px}.bleft{width:700px;background:#fff;border-radius:18px;padding:28px 30px;height:480px}
.bar{display:flex;align-items:center;margin:18px 0}.bl{width:120px;flex:none;font-size:17px;font-weight:800}.track{display:flex;align-items:center;gap:12px}.track b{font-size:24px;font-weight:750;white-space:nowrap}
.fill{flex:none;height:46px;border-radius:8px}.fill.navy{background:%(n)s}.fill.or{background:%(o)s}
.bright{flex:1;display:flex;flex-direction:column;gap:16px;height:480px}.hero{background:%(n)s;color:#fff;border-radius:18px;padding:22px 28px;font-size:19px;font-weight:700}.hero .num{color:#e6ab8c;font-size:76px}
.hero.alt{background:%(o)s}.hero.alt .num{color:#fff;font-size:64px}.buyer{background:#fff;border:2px solid %(n)s;border-radius:14px;padding:18px 24px;font-size:18px}
.risks{display:flex;gap:22px;margin-top:8px}.risk{flex:1;background:#fff;border-radius:18px;padding:24px;height:406px;position:relative}
.risk h3{font-size:23px;line-height:1.3;margin:16px 0 20px;height:62px}.risk ul{padding-left:20px;margin:0;font-size:17px;line-height:1.4}.risk li{margin-bottom:10px}
.st{position:absolute;left:24px;bottom:20px;font-size:14px;font-weight:800;color:#626b76}
.pilot{display:flex;gap:22px;margin-top:30px}.pilot>div{background:#fff;border-radius:18px;padding:24px;height:290px;flex:1}
.pilot .m{font-size:30px;font-weight:750;line-height:1.3}.pilot .go{background:%(n)s;color:#fff;font-size:18px;line-height:1.45}.pilot .go .num{color:#e6ab8c;font-size:76px}
.pilot ul{padding-left:20px;font-size:19px;line-height:1.4}.pilot li{margin-bottom:14px}
.cover{background:%(n)s;color:#fff}.cover .t{position:absolute;left:96px;top:170px}.cover .acko{font-size:150px;font-weight:750;color:#e6ab8c;line-height:1}
.cover h2{font-size:58px;margin:10px 0 24px;font-weight:750}.cover p{font-size:23px;margin:0;color:#c4cbd4}.cover .who{margin-top:70px;font-size:26px;font-weight:800;color:#fff}
.cover .disc{position:absolute;left:96px;bottom:34px;font-size:13px;color:#c4cbd4}.cover .prog i.done,.cover .prog i{background:#56616f}.cover .prog i.now{background:%(o)s}
""" % {"c": CREAM, "n": NAVY, "o": ORANGE}

def progress(n):
    return "<div class='prog'>%s</div>" % "".join("<i class='%s'></i>" % ("now" if i == n else "done" if i < n else "") for i in range(1, 11))

html = FONTS
for i, sl in enumerate(slides, 1):
    if sl is None:
        html += ("<section class='cover'>" + progress(1) + "<div class='t'><div class='acko'>Acko</div><h2>Motor claim voice agent</h2>"
                 "<p>Verify the caller, then check or file a claim, in English or Hindi.</p><p class='who'>Antara Pusalkar \u00b7 Section B</p></div>"
                 "<div class='disc'>Mesa School case study. Mock API and data. Not affiliated with or endorsed by Acko.</div></section>")
    else:
        title, body, src = sl
        html += "<section>%s<h1>%s</h1><div class='body'>%s</div><div class='src'>%s</div><div class='pg'>%d / 10</div></section>" % (progress(i), title, body, src, i)

page = "<!DOCTYPE html><meta charset='utf-8'><style>@page{size:1280px 720px;margin:0}*{box-sizing:border-box}body{margin:0}%s</style>%s" % (CSS, html)
render(page, "pitch_deck.pdf")

# Animated copy of the same slides for presenting in a browser
SHOW = """html,body{height:100%;background:#1f2a37;overflow:hidden}
section{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) scale(var(--z,1));visibility:hidden;opacity:0;transition:opacity .45s}
section.on{visibility:visible;opacity:1}
@keyframes up{from{opacity:0;translate:0 22px}to{opacity:1;translate:0 0}}
.on h1,.on .body>*,.on .cover .t>*,.cover.on .t>*{animation:up .7s cubic-bezier(.2,.7,.2,1) both}
.on .body>*:nth-child(2),.cover.on .t>*:nth-child(2){animation-delay:.18s}
.on .body>*:nth-child(3),.cover.on .t>*:nth-child(3){animation-delay:.34s}
.on .body>*:nth-child(4),.cover.on .t>*:nth-child(4){animation-delay:.5s}
.on .row>*,.on .risk,.on .say{animation:up .6s both}.on .row>*:nth-child(2),.on .risk:nth-child(2),.on .say:nth-of-type(2){animation-delay:.2s}
.on .row>*:nth-child(3),.on .risk:nth-child(3),.on .say:nth-of-type(3){animation-delay:.4s}
.hint{position:fixed;right:14px;bottom:8px;font:12px Inter,sans-serif;color:#c4cbd4}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"""
JS = """<div class='hint'>click or arrow keys</div><script>
const s=[...document.querySelectorAll('section')];let i=Math.min(Math.max((+location.hash.slice(1)||1)-1,0),s.length-1);
function z(){document.body.style.setProperty('--z',Math.min(innerWidth/1280,innerHeight/720))}
function go(n){i=Math.min(Math.max(n,0),s.length-1);s.forEach((e,k)=>e.classList.toggle('on',k===i));history.replaceState(null,'','#'+(i+1))}
addEventListener('resize',z);addEventListener('keydown',e=>{if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();go(i+1)}if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();go(i-1)}});
addEventListener('click',e=>{if(!e.target.closest('a'))go(i+(e.clientX<innerWidth/3?-1:1))});z();go(i);</script>"""
(HERE / "deck.html").write_text(page.replace("<meta charset='utf-8'>", "<meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Acko motor claim voice agent: deck</title>", 1).replace("</style>", SHOW + "</style>", 1) + JS, encoding="utf-8")

# ---------- ONE-PAGE NOTE ----------
def table(rows):
    return "<table>" + "".join("<tr>" + "".join("<%s>%s</%s>" % ("th" if i == 0 else "td", c, "th" if i == 0 else "td") for c in r) + "</tr>" for i, r in enumerate(rows)) + "</table>"

note = ("<main><h1>Acko motor claim voice agent: speed, cost, business case</h1><p>%s \u00b7 Section B \u00b7 Mesa case study, mock data.</p>" % NAME
    + "<h2>Speed</h2><p>Median reply delay <b>%.2f s</b>, worst <b>%.1f s</b>, over %d replies in %d test calls (Bolna logs). Measured from the caller\u2019s words being transcribed "
      "to the first agent audio; it leaves out the end-of-speech wait and the network. The slowest replies (6 to 9 s) came in one mostly Hindi web call.</p>" % (CALL["median_s"], CALL["worst_s"], CALL["replies"], CALL["calls"])
    + "<h2>Test results</h2><p>%d of %d cases passed, %d failed (test_log.md).</p>" % (passed, len(res), failed)
    + "<h2>Cost per call</h2>" + table([["Per call (5 min, estimate)", "Person", "Voice agent"],
        ["Rate per minute", "\u20b928 (Edesy 2026, a voice AI vendor)", "$0.04 (my Bolna dashboard) \u00d7 \u20b992.4 per $ (therupix.in, 22 Dec 2026)"],
        ["Cost per call", "\u20b9140", "about \u20b918.5"]])
    + "<p>Billed so far: $%.2f for %.1f minutes of test calls.</p>" % (CALL["billed_usd"], CALL["minutes"])
    + "<h2>Business case</h2><p>At 10,000 claim calls a month (estimate) with 20% going to a person (estimate): today \u20b914.0 lakh, with the agent about \u20b94.65 lakh, "
      "<b>saving about \u20b99.35 lakh a month</b>. Setup \u20b93 lakh (estimate) pays back in about 0.3 months.</p>"
    + "<h2>Limits today</h2><p>No live transfer to a person: the agent announces it and ends the call. Safety and ownership rules sit in the prompt. Backups are saved for speech-to-text, LLM and voice, not yet tested in a call.</p><p>Human handoff: as instructed by the evaluator, the agent says 'I am transferring you to a human' and ends the call. No live call transfer is connected.</p><p>As instructed: the agent announces the transfer and ends the call (no live transfer), and no Telegram or email message is sent.</p>"
    + "<h2>Decision</h2><p>Run a 4-week pilot. Go if 60% or more of claim calls finish correctly with no person, with zero data leaks and zero claims filed without a yes (targets).</p></main>")
css = "@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:-apple-system,Arial,sans-serif;color:#1f2a37}main{padding:16mm}table{border-collapse:collapse;width:100%}h1{font-size:18pt}h2{font-size:12.5pt;color:#b9603f;margin:5mm 0 1mm}p{font-size:10.5pt;line-height:1.4;margin:1mm 0}td,th{border-bottom:1px solid #dde1e8;text-align:left;vertical-align:top;padding:1.5mm 2mm;font-size:9.5pt}"
render("<!DOCTYPE html><meta charset='utf-8'><style>%s</style>%s" % (css, note), "one_pager.pdf")
print("Built")
