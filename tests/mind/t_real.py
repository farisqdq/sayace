"""Real claude -p, the app's own planning functions, and a small pretend Calendar and Slack (t_real_server.py). About 4 calls."""
import ast, json, os, re, subprocess, sys, threading, time, queue
from pathlib import Path
import tempfile
beside = os.path.dirname(os.path.abspath(__file__)); here = tempfile.mkdtemp(); os.chdir(here)
SRC = open(os.path.join(beside, "ace.pyw"), encoding="utf-8").read()
tree = ast.parse(SRC)
a = SRC[:SRC.index("# Things done in the background without a job")].count("\n"); b = SRC[:SRC.index("def file_wanted(")].count("\n")
body = [n for n in tree.body if a < n.lineno <= b]
ns = {"re": re, "json": json, "os": os, "time": time, "threading": threading, "Path": Path, "DATA_DIR": Path(here), "options": {}, "events": queue.Queue(),
      "hide_secrets": lambda t: t, "did": lambda *a: None, "limited": lambda: False, "plan_limit": lambda t: False, "today_line": lambda: time.strftime("%A %d %B %Y"),
      "why_failed": lambda e, *a, **k: "failed " + str(e)[:200], "CALL": {"on": False}, "auto_running": False}
ns.setdefault("guest_on", lambda: False)
exec(compile(ast.Module(body=body, type_ignores=[]), "ace", "exec"), ns)
config = {"mcpServers": {k: {"command": sys.executable, "args": [beside + "/t_real_server.py", k, here + "/called.txt"]} for k in ("calendar", "slack")}}
Path("mcp.json").write_text(json.dumps(config))
def apps_claude(prompt, extra, timeout, halt):
    env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}; env["ENABLE_TOOL_SEARCH"] = "false"
    p = subprocess.run(["claude", "-p", "--no-session-persistence", "--output-format", "stream-json", "--verbose", "--setting-sources", "user",
                        "--permission-mode", "default", "--disable-slash-commands", "--tools", "", "--strict-mcp-config", "--mcp-config", "mcp.json"] + extra,
                       input=prompt, capture_output=True, text=True, timeout=timeout, env=env)
    return p.returncode, p.stdout, p.stderr
ns["apps_claude"] = apps_claude
ns["APPS"].update(known=True, at=time.time(), servers=[{"name": "calendar", "status": "connected"}, {"name": "slack", "status": "connected"}],
                  tools=["mcp__calendar__list_events", "mcp__calendar__delete_event", "mcp__slack__slack_search_users", "mcp__slack__slack_send_message"])
said_out = []
ns["box_say"] = lambda text, shown=None, **k: said_out.append(shown or text)
ns["app_ask_yes"] = lambda box, plan: said_out.append(ns["app_shown"](plan))
for kind, verb, said in (("calendar", "delete", "cancel my meeting with Ben"), ("slack", "send", "message Ben on Slack that the build is done")):
    said_out.clear(); t = time.time()
    ns["app_prepare"](lambda: False, kind, verb, said, False, False)
    while not ns["events"].empty(): ns["events"].get()[1](None)
    print("==", said, "(%.1f s)" % (time.time() - t)); print("\n".join(said_out))
print("tools called:", Path("called.txt").read_text().split())
