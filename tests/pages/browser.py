"""The real loading code of a watch against the real Chromium: the co-work browser's background tab, and the user's own
browser through Ace's own extension."""
import ast, base64, html, io, json, pathlib, queue, re, shutil, socket, tempfile, subprocess, sys, threading, time, hashlib, random, uuid
import urllib.error, urllib.parse, urllib.request, http.server
from websockets.sync.server import serve
src = (pathlib.Path(__file__).resolve().parents[2] / "screen_answer.pyw").read_text(encoding="utf-8")
ns = {k: v for k, v in globals().items() if not k.startswith("__")}
ns.update(__name__="x", auto_running=False, log_error=lambda w: print("LOGGED", w, sys.exc_info()[1]), APP_VERSION="1.0",
          DATA_DIR=pathlib.Path("/tmp"), options={},
          READING={"getting": 0, "run": 1}, private_address=lambda address: "", front_title=lambda: "My grades page - Chromium")
want = {"Browser", "ExtensionBrowser", "EXTENSION_FILES", "EXTENSION_VERSION", "extension_link", "port_open", "WATCH_TABS",
        "WATCH_PAGE_SCRIPT", "MONEY_SHOWN", "page_items", "price_of", "item_print", "page_trouble", "watch_in_tab",
        "watch_plain", "watch_through_own", "watch_overlap", "watch_load", "front_is_site", "site_name", "WATCH_SITES", "title_print"}
for node in ast.parse(src).body:
    name = getattr(node, "name", None) or (getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) else "")
    if name in want:
        exec(compile(ast.Module([node], []), "ace", "exec"), ns)
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra, flush=True)
AGENTS = []
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        AGENTS.append((s.path, s.headers.get("User-Agent", ""), s.headers.get("Cookie")))
        code = {"/gone": 404, "/blocked": 403}.get(s.path, 200)
        s.send_response(code); s.send_header("Content-Type", "text/html")
        if s.path == "/set":
            s.send_header("Set-Cookie", "who=signedin; SameSite=Lax; Max-Age=999; HttpOnly")
        s.end_headers()
        signed = "who=signedin" in (s.headers.get("Cookie") or "")
        if s.path == "/private" and not signed:
            body = "<title>Sign in</title><form><input type=password></form><p>Sign in to see your grades"
        elif s.path == "/private":
            body = "<title>Grades</title><ul><li>Chemistry 88</li><li>English 91</li></ul>"
        else:
            body = "<title>Jobs</title><ul id=l><li><a href=/j/1>Installer</a></li></ul><script>setTimeout(()=>{document.getElementById('l').insertAdjacentHTML('beforeend','<li><a href=/j/2>Dispatcher added by script</a></li>')},200)</script>"
        s.wfile.write(body.encode())
    def log_message(s, *a): pass
web = http.server.ThreadingHTTPServer(("127.0.0.1", 8477), H); threading.Thread(target=web.serve_forever, daemon=True).start()
base = "http://127.0.0.1:8477"
scratch = pathlib.Path(tempfile.mkdtemp())
ext = scratch / "i_ext2"; ext.mkdir(exist_ok=True)
for name, body in ns["EXTENSION_FILES"].items():
    (ext / name).write_text(body.replace("9334", "9478"))
link = ns["extension_link"]
def handler(sock):
    link["socket"] = sock
    try:
        for message in sock:
            if not message.startswith('{"hello"'):
                link["replies"].put(message)
    finally:
        link["socket"] = None
ws = serve(handler, "127.0.0.1", 9478, max_size=None); threading.Thread(target=ws.serve_forever, daemon=True).start()
ns["Browser"].PORT = 9479
profile = scratch / "i_profile"; shutil.rmtree(profile, ignore_errors=True)
chrome = subprocess.Popen(["xvfb-run", "-n", sys.argv[1], "/opt/pw-browsers/chromium", "--no-sandbox", "--no-first-run",
                           f"--user-data-dir={profile}", "--remote-debugging-port=9479", f"--load-extension={ext}",
                           f"--disable-extensions-except={ext}", "--disable-features=DisableLoadExtensionCommandLineSwitch",
                           base + "/set"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        time.sleep(0.2)
        if ns["port_open"](9479) and ns["Browser"].tabs():
            break
    time.sleep(2)
    Browser = ns["Browser"]
    front = Browser()
    ev = lambda e: front.call("Runtime.evaluate", expression=e, returnByValue=True)["result"].get("value")
    before = [t["url"] for t in Browser.tabs()]
    seen_during = []
    def spy():
        end = time.time() + 3
        while time.time() < end:
            seen_during.append((ev("document.visibilityState"), [t["url"] for t in Browser.tabs()]))
            time.sleep(0.2)
    t = threading.Thread(target=spy); t.start()
    status, address, source = ns["watch_in_tab"](base + "/jobs"); t.join()
    items, info = ns["page_items"](source, address)
    check("background tab: the page is read as rendered, scripts and all", status == 200 and any("added by script" in i["text"] for i in items), (status, items))
    check("background tab: the tab in front stayed in front", all(v == "visible" for v, _ in seen_during), seen_during[:3])
    check("background tab: nobody else sees it as a page to work in", all(urls == before for _, urls in seen_during), seen_during[-6:])
    with urllib.request.urlopen("http://127.0.0.1:9479/json") as r:
        pages = [p["url"] for p in json.load(r) if p["type"] == "page"]
    check("background tab: closed afterwards", base + "/jobs" not in pages and not ns["WATCH_TABS"], pages)
    status, address, source = ns["watch_in_tab"](base + "/private")
    items, info = ns["page_items"](source, address)
    check("background tab: with the browser's sign-in", ns["page_trouble"](status, address, items, info) == "ok" and any("Chemistry 88" in i["text"] for i in items), items)
    status, address, source = ns["watch_in_tab"](base + "/gone")
    check("background tab: 404 is seen", status == 404, status)
    status, address, source = ns["watch_in_tab"]("http://127.0.0.1:8999/down")
    items, info = ns["page_items"](source, address)
    check("background tab: a server that is down is a failure", ns["page_trouble"](status, address, items, info) == "fail", (status, address))
    w = lambda url, **more: dict({"url": url, "browser": "task", "plain": True, "seen": [], "title": "My grades page"}, **more)
    check("watch_load uses the co-work browser while it is open", ns["watch_load"](w(base + "/private"))[0] == "ok")
    ns["auto_running"] = True
    check("a job running: the load gives way", ns["watch_load"](w(base + "/jobs"))[0] == "busy")
    ns["auto_running"] = False
    # plain request
    AGENTS.clear(); status, address, source = ns["watch_plain"](base + "/jobs")
    check("plain request: Ace says who it is and sends no sign-in", AGENTS[-1][1] == "Ace/1.0" and AGENTS[-1][2] is None and status == 200, AGENTS)
    check("plain request: 403 and 404 come back as such", ns["watch_plain"](base + "/blocked")[0] == 403 and ns["watch_plain"](base + "/gone")[0] == 404)
    front.close()
    # the user's own browser, through the extension
    for _ in range(100):
        time.sleep(0.2)
        if link["socket"]:
            break
    check("the extension connected", link["socket"])
    if link["socket"]:
        front = Browser(); front.call("Page.navigate", url=base + "/jobs"); time.sleep(1); front.close()
        count = len(Browser.tabs()); AGENTS.clear()
        got = ns["watch_through_own"](base + "/private", "My grades page")
        check("own browser, same site in front: the page with its sign-in, and no tab opened", got and got[0] == 200 and "Chemistry 88" in got[2] and len(Browser.tabs()) == count, got)
        got = ns["watch_through_own"]("http://localhost:8477/private", "My grades page")
        check("own browser, another site in front: not asked", got is None, got)
        ns["Browser"].PORT = 1
        kind, items, _ = ns["watch_load"](w(base + "/private", browser="own", plain=False, seen=[]))
        check("watch_load: an own-browser watch that needs the sign-in gets it", kind == "ok", (kind, items))
        link_was, link["socket"] = link["socket"], None
        check("watch_load: browser not connected and it needs the sign-in: skipped", ns["watch_load"](w(base + "/private", browser="own", plain=False))[0] == "skip")
        check("watch_load: plain request that meets a sign-in page: skipped, not paused", ns["watch_load"](w(base + "/private", browser="own", plain=True))[0] == "skip")
        check("watch_load: a public page needs no browser", ns["watch_load"](w(base + "/jobs", browser="own", plain=True))[0] == "ok")
        link["socket"] = link_was
finally:
    chrome.terminate()
    subprocess.run(["pkill", "-f", str(profile)])
print("%d/%d END" % (sum(ok), len(ok)))
