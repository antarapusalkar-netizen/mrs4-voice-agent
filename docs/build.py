"""Builds pitch_deck.pdf and one_pager.pdf. Run: python3 docs/build.py"""
import subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).parent
NAME, SECTION, ROLL = "Antara Pusalkar", "[section]", "[roll number]"
# Business case inputs. Everything marked estimate is an assumption, not Acko data.
CALLS, MINUTES, HUMAN_PER_MIN, USD_PER_MIN, FX, HANDOFF, SETUP = 10000, 5, 28, 0.06, 90, 0.20, 300000
human = MINUTES * HUMAN_PER_MIN
ai = MINUTES * USD_PER_MIN * FX
today = CALLS * human
new = CALLS * ai + CALLS * HANDOFF * human
saving = today - new
payback = SETUP / saving
lakh = lambda v: "₹%.1f lakh" % (v / 100000)
EDESY = '<a href="https://edesy.in/blog/ai-vs-human-call-center-cost-comparison-india-2026">Edesy 2026, a voice AI vendor</a>'
BOLNA = '<a href="https://www.bolna.ai/docs/pricing/call-pricing">Bolna call pricing</a>'
REPO = "https://github.com/antarapusalkar-netizen/mrs4-voice-agent"

def table(rows, head=True):
    out = "<table>"
    for i, r in enumerate(rows):
        tag = "th" if head and i == 0 else "td"
        out += "<tr>" + "".join("<%s>%s</%s>" % (tag, c, tag) for c in r) + "</tr>"
    return out + "</table>"

def box(title, text):
    return '<div class="box"><h3>%s</h3><p>%s</p></div>' % (title, text)

def grid(*boxes):
    return '<div class="grid">%s</div>' % "".join(boxes)

cost_rows = [["Per call (%d min, estimate)" % MINUTES, "Human", "Voice agent"],
             ["Rate per minute", "₹%d (%s)" % (HUMAN_PER_MIN, EDESY), "$%.2f (%s), at ₹%d/$ (estimate)" % (USD_PER_MIN, BOLNA, FX)],
             ["Cost per call", "₹%d" % human, "₹%d" % ai]]
month = ("At %s claim calls a month (estimate) with %d%% going to a human (estimate): today %s, with agent %s, "
         "<b>saving %s a month</b>. Setup %s (estimate) pays back in %.1f months." %
         (f"{CALLS:,}", HANDOFF * 100, lakh(today), lakh(new), lakh(saving), lakh(SETUP), payback))

tests = [["1 New claim","9 Date corrected"],["2 Claim status","10 Future date"],["3 Settled claim","11 'Just a dent'"],
         ["4 Wrong date of birth","12 'How much money?'"],["5 Unknown policy","13 Injury"],["6 Lapsed policy","14 Dispute"],
         ["7 Unknown claim","15 Hindi switch"],["8 Someone else's claim","16 Tool failure"],["","17 Slow tool"]]
test_rows = [["Case", "Result", "Case", "Result"]] + [[a, "Not run" if a else "", b, "Not run"] for a, b in tests]

slides = [
 ("Acko · Motor claim voice agent", "<p class='big'>Verify the caller, then file or check a claim, in English or Hindi.</p><p>%s · Section %s · Roll %s</p><p class='small'>Mesa School case study. Mock API and data. Not affiliated with or endorsed by Acko.</p>" % (NAME, SECTION, ROLL)),
 ("The problem", grid(box("Who calls", "A policy holder after an accident, theft or flood. Often stressed, sometimes at the roadside, in English or Hindi."),
     box("Why it is costly", "A long call: verify, collect facts, read back, give a claim number. A mistake costs trust at the worst moment."),
     box("How many", "%s claim calls a month. <b>Estimate</b> used for sizing; not an Acko figure." % f"{CALLS:,}"),
     box("Cost today", "About ₹%d a call: %d min (estimate) × ₹%d a minute (%s)." % (human, MINUTES, HUMAN_PER_MIN, EDESY)))),
 ("Why voice AI, why now", grid(box("Answers at once", "Designed to take the first notice of loss at any hour, without a queue."),
     box("Does the routine work", "Verifies the holder, reads claim status, next step and missing documents, registers a new claim."),
     box("Two languages", "Starts in English and follows the caller into Hindi."),
     box("Knows its limit", "Injury, dispute or a request for a person ends in a handoff announcement; live transfer is still to be connected."))),
 ("Live demo", grid(box("Web-call link", "To be added after testing."), box("60-second recording", "To be added after testing."),
     box("Try this", "POL-100102, born 3 September 1987: \"Where is my claim?\""), box("Code, prompt and tests", '<a href="%s">%s</a>' % (REPO, REPO)))),
 ("Call flow", "<div class='flow'><span>Greet</span>→<span>Policy number + date of birth</span>→<span class='tool'>verify_policy</span>→<span>New claim or status?</span></div>"
     "<div class='flow'><b>New claim</b><span>Date, type, what happened</span>→<span>Read back, clear yes</span>→<span class='tool'>file_claim</span>→<span>Claim ID, slowly</span></div>"
     "<div class='flow'><b>Status</b><span>Claim ID</span>→<span class='tool'>get_claim_status</span>→<span>Is it this caller's?</span>→<span>Status, next step, documents</span></div>"
     + grid(box("Edge 1 · Not verified", "Ask date of birth once more. Second failure: announce handoff, end. Share nothing."),
            box("Edge 2 · Lapsed policy", "Do not file. Offer a renewal call from a colleague."),
            box("Edge 3 · Injury or dispute", "Stop. For injury say call 112. Announce handoff to a human, end the call."))),
 ("Under the hood", table([["Part", "What runs"], ["Platform", "Bolna, configured through the Bolna API (deploy.py)"],
     ["Speech to text", "Deepgram nova-3 (English); Bolna transcriber (Hindi)"], ["LLM", "Gemma 4 26B (google/gemma-4-26B-A4B-it), temperature 0.2"],
     ["Text to speech", "ElevenLabs eleven_turbo_v2_5"], ["Tools and API", "verify_policy (GET policies), get_claim_status (GET claims), file_claim (POST claims)"],
     ["Handoff", "Agent says \"I am transferring you to a human\" and ends the call. No live transfer is connected yet."]])),
 ("Proof", "<p>17 test cases from the case study. Test calls have not been run yet, so no result or latency is claimed.</p>" + table(test_rows)
     + "<p>Latency, median and worst: not measured yet.</p>"),
 ("Business case", table(cost_rows) + "<p class='big'>%s</p><p class='small'>Voice rate is the list price; actual cost will be read from call logs.</p>" % month),
 ("Risks and guardrails", table([["Risk", "How the agent is told to prevent it"],
     ["Details reach the wrong person", "Nothing shared before verified is true. A claim is read only if its policy number matches the verified one."],
     ["Wrong or unwanted claim filed", "All four details read back; file only after a clear yes; no future dates; never file twice."],
     ["Injured or upset caller kept in the bot", "Safety check on every turn: injury, dispute or request for a human ends in handoff."]])
     + "<p class='small'>These are prompt rules, not code checks. The pilot should add a server-side ownership check and a live transfer.</p>"),
 ("Pilot and ask", grid(box("4-week pilot", "Week 1 test and fix. Weeks 2–3 after-hours calls. Week 4 a share of daytime calls."),
     box("The metric", "Share of claim calls finished correctly with no human."),
     box("Go / no-go (targets)", "Go if 60% or more, with zero data leaks and zero claims filed without a yes. Otherwise stop."),
     box("Our ask", "A 4-week pilot, a live transfer number with staff behind it, real call volume and cost data."))),
]

def pdf(html, out, size, css):
    page = """<!DOCTYPE html><meta charset="utf-8"><style>@page{size:%s;margin:0}*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:#16181d}a{color:#2957c4}
table{border-collapse:collapse;width:100%%}td,th{border-bottom:1px solid #dde1e8;text-align:left;vertical-align:top}%s</style>%s""" % (size, css, html)
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "p.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless", "--disable-gpu",
                        "--no-pdf-header-footer", "--user-data-dir=" + d + "/c", "--print-to-pdf=" + str(HERE / out), src.as_uri()],
                       check=True, capture_output=True, timeout=90)

deck = "".join("<section><h%d>%s</h%d>%s<footer>%d / 10</footer></section>" % (1, t, 1, b, i) for i, (t, b) in enumerate(slides, 1))
pdf(deck, "pitch_deck.pdf", "13.333in 7.5in", """section{width:13.333in;height:7.5in;padding:.6in .7in;page-break-after:always;position:relative;overflow:hidden;background:#fbfaf7}
h1{font-size:34pt;margin:0 0 .3in}p{font-size:15pt;line-height:1.4}.big{font-size:19pt}.small{font-size:11pt;color:#666}
.grid{display:flex;flex-wrap:wrap;gap:.2in;margin-top:.15in}.box{flex:1 1 40%;background:#fff;border:1px solid #dde1e8;border-radius:10px;padding:.14in .2in}
.box h3{margin:0;font-size:15pt;color:#2957c4}.box p{margin:.06in 0 0;font-size:13.5pt}td,th{padding:.07in .1in;font-size:13pt}
.flow{display:flex;align-items:center;gap:.1in;margin:.12in 0;font-size:13pt}.flow span{border:1.5px solid #16181d;border-radius:8px;padding:.08in .12in}
.flow .tool{border-color:#c4621a;color:#c4621a}footer{position:absolute;right:.4in;bottom:.3in;font-size:10pt;color:#888}""")

note = ("<main><h1>Acko motor claim voice agent: speed, cost, business case</h1><p>%s · Mesa case study, mock data.</p>" % NAME
  + "<h2>Speed</h2><p>Not measured yet: no test call has been run. Median and worst response time will be taken from Bolna call logs.</p>"
  + "<h2>Cost per call</h2>" + table(cost_rows)
  + "<h2>Business case</h2><p>%s</p><p>If calls are billed above the list rate, or run longer, the saving falls.</p>" % month
  + "<h2>Limits today</h2><p>No live transfer to a human: the agent announces it and ends the call. Safety and ownership rules sit in the prompt.</p>"
  + "<h2>Decision</h2><p>Run a 4-week pilot. Go if 60% or more of claim calls finish correctly with no human, with zero data leaks and zero claims filed without a yes (targets).</p></main>")
pdf(note, "one_pager.pdf", "A4", "main{padding:16mm}h1{font-size:18pt}h2{font-size:12.5pt;color:#2957c4;margin:5mm 0 1mm}p{font-size:10.5pt;line-height:1.4;margin:1mm 0}td,th{padding:1.5mm 2mm;font-size:9.5pt}")
print("Built. saving/month", saving, "payback", round(payback, 2))
