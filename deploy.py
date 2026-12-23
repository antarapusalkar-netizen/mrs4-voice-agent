"""Updates the Acko voice agent on Bolna from the files in agent/.
Keys and phone numbers come from .env, which is never committed.
Run:  python3 deploy.py
"""
import json, re, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).parent
AGENT_ID = "efea916a-af08-42c9-bd31-fadabddf863b"
TOOLS = ["verify_policy", "get_claim_status", "file_claim", "transfer_call"]


def load_env():
    lines = (ROOT / ".env").read_text(encoding="utf-8").splitlines()
    env = dict(l.split("=", 1) for l in lines if "=" in l and not l.startswith("#"))
    return {k.strip(): v.strip() for k, v in env.items()}


def bolna(env, method, path, body=None):
    req = urllib.request.Request(
        "https://api.bolna.ai" + path,
        data=json.dumps(body).encode() if body else None,
        method=method,
        headers={"Authorization": "Bearer " + env["BOLNA_API_KEY"],
                 "Content-Type": "application/json", "User-Agent": "curl/8"},
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        sys.exit("Bolna error %s: %s" % (e.code, e.read().decode()[:1500]))


def fill(text, env):
    return re.sub(r"\$\{(\w+)\}", lambda m: env[m.group(1)], text)


def build(env):
    config = json.loads((ROOT / "agent/agent_config.json").read_text(encoding="utf-8"))
    prompt = (ROOT / "agent/prompt.md").read_text(encoding="utf-8").strip()
    tools, params = [], {}
    for name in TOOLS:
        t = json.loads(fill((ROOT / "agent/tools" / (name + ".json")).read_text(encoding="utf-8"), env))
        value = t.pop("value")
        if t["key"] == "transfer_call":
            value["param"] = json.dumps(value["param"])
        tools.append(t)
        params[t["name"]] = value
    tool_config = config["tasks"][0]["tools_config"]
    tool_config["api_tools"] = {"tools": tools, "tools_params": params}
    for language in tool_config["multilingual_config"]["languages"].values():
        language["system_prompt"] = prompt
    return {"agent_config": config, "agent_prompts": {"task_1": {"system_prompt": prompt}}}


if __name__ == "__main__":
    env = load_env()
    print(bolna(env, "PUT", "/v2/agent/" + AGENT_ID, build(env)).get("status"))
    live = bolna(env, "GET", "/v2/agent/" + AGENT_ID)
    tc = live["tasks"][0]["tools_config"]
    print("Tools on agent:", [t["name"] for t in tc["api_tools"]["tools"]])
    print("Languages:", list(tc["multilingual_config"]["languages"]))
