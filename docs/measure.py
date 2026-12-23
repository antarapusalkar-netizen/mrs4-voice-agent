"""Writes docs/calls.json: call count, reply delay and billed cost from Bolna call logs. Run: python3 docs/measure.py"""
import json, statistics, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
import deploy

env = deploy.load_env()
calls = deploy.bolna(env, "GET", "/v2/agent/%s/executions" % deploy.AGENT_ID)["data"]
delays, seconds, cents, n = [], 0.0, 0.0, 0
for call in calls:
    logs = deploy.bolna(env, "GET", "/executions/%s/log" % call["id"])
    items = logs.get("data", logs) if isinstance(logs, dict) else logs
    heard = asked = None
    for item in items:
        kind = (item.get("component"), item.get("type"))
        if kind == ("transcriber", "response"):
            heard, asked = datetime.fromisoformat(item["created_at"]), False
        elif kind == ("synthesizer", "request") and heard:
            asked = True
        elif kind == ("synthesizer", "response") and heard and asked:
            delays.append((datetime.fromisoformat(item["created_at"]) - heard).total_seconds())
            heard = None
    if call.get("conversation_duration"):
        n += 1
        seconds += call["conversation_duration"]
        cents += call["total_cost"]
out = {"calls": n, "replies": len(delays), "median_s": round(statistics.median(delays), 2), "worst_s": round(max(delays), 2),
       "minutes": round(seconds / 60, 1), "billed_usd": round(cents / 100, 2)}
(HERE / "calls.json").write_text(json.dumps(out, indent=2) + "\n")
print(out)
print(sorted(round(d, 2) for d in delays))
