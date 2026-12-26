"""The review's fixes, on the parts that need no window, pulled out of screen_answer.pyw with ast. Plain python3."""
import ast, base64, json, pathlib, queue, re, subprocess, sys, threading, time, urllib.parse, hashlib, html, uuid, random
here = pathlib.Path(__file__).parent
TREE = ast.parse((here.parents[1] / "screen_answer.pyw").read_text(encoding="utf-8"))
def load(want, **extra):
    ns = {"re": re, "json": json, "time": time, "threading": threading, "subprocess": subprocess, "urllib": urllib, "queue": queue,
          "base64": base64, "hashlib": hashlib, "html": html, "uuid": uuid, "random": random, "auto_running": False,
          "private_address": lambda address: "", "private_here": lambda *a: "", **extra}
    for node in TREE.body:
        name = getattr(node, "name", None)
        if isinstance(node, ast.Assign):
            t = node.targets[0]
            name = getattr(t, "id", None) or (getattr(t.elts[0], "id", None) if isinstance(t, ast.Tuple) else None)
        if name in want:
            exec(compile(ast.Module([node], []), "ace", "exec"), ns)
    return ns
ok = []
def check(label, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + label, "" if good else extra, flush=True)

print("-- prices and limits")
ns = load({"price_of", "price_limit", "fits_price", "MONEY_SHOWN"})
L, P = ns["price_limit"], ns["price_of"]
for words, want in (("a laptop with up to 16 GB", None), ("jobs at most 10 miles away", None), ("a tv under 65 inches under 400 dollars", (400.0, True)),
                    ("a condenser under 900", (900.0, True)), ("under 5k", (5000.0, True)), ("a flat under 1500 within 3 miles", (1500.0, True)),
                    ("no more than $30", (30.0, False)), ("900 dollars or less", (900.0, False)), ("less than £30", (30.0, True)),
                    ("10 miles or less", None), ("under 900 a month", (900.0, True))):
    check(f"limit of '{words}' is {want}", L(words) == want, L(words))
for text, want in (("$1,450.00 or 4 payments of $362.50", 1450.0), ("$1,450 ($99 deposit)", 1450.0), ("4 x $25 or $99", 99.0),
                   ("Deposit: $50, price $700", 700.0), ("$500 down from $600", 500.0), ("$40 per week or $900", 900.0),
                   ("$99 deposit", None), ("Van for $3,000 a bargain", 3000.0)):
    check(f"price of '{text}' is {want}", (P(text) or (None,))[0] == want, P(text))

print("-- robot checks")
ns = load({"page_items", "page_trouble", "price_of", "MONEY_SHOWN"})
def trouble(body, title="T", status=200):
    items, info = ns["page_items"](f"<title>{title}</title><body>{body}", "http://x/p")
    return ns["page_trouble"](status, "http://x/p", items, info)
for body in ("<p>Please verify you are human</p>", "<p>Access Denied</p><p>You do not have permission.</p>", "<p>Complete the CAPTCHA to continue</p>",
             "<p>One more step. Please complete the security check to access the site.</p>"):
    check(f"still a robot check: {body[:60]}", trouble(body) == "robot", trouble(body))
check("still a robot check: 'Security check' as the title", trouble("<p>wait</p>", "Security check") == "robot")
for body in ("<ul><li><a href=/j/1>Installer</a></li></ul><p>protected by reCAPTCHA</p>", "<ul><li><a href=/j/1>Security check: guard wanted</a></li></ul>",
             "<ul><li>Condenser $500</li></ul><p>Every seller passes our security check.</p>"):
    check(f"an ordinary page: {body[:60]}", trouble(body) == "ok", trouble(body))

print("-- the same page or another one, without the sign-in")
ns = load({"page_items", "page_trouble", "price_of", "MONEY_SHOWN", "item_print", "watch_overlap", "title_print", "watch_load"},
          Browser=type("B", (), {"PORT": 1}), port_open=lambda p: False, log_error=lambda w: print("LOGGED", w, sys.exc_info()[1]))
def plain(title, body):
    ns["watch_plain"] = lambda url: (200, url, f"<title>{title}</title><ul>{body}</ul>")
    return ns["watch_load"]({"url": "http://x/p", "browser": "own", "plain": True, "seen": ["nothing like it"],
                             "title": "(3) Openings at Acme", "plain_title": "(3) Openings at Acme"})[0]
check("all new, same title but for the count: looked at", plain("(5) Openings at Acme", "<li>Night installer</li>") == "ok")
check("all new and another title: left for the browser", plain("Welcome to Acme", "<li>Join us today</li>") == "skip")
check("all new with a sign-in box: left for the browser", plain("Openings at Acme", "<li>Join us</li></ul><input type=password><p>" + "words " * 200) == "skip")

print("-- what starts and stops a watch")
STORE = []
ns = load({"page_watch_command", "page_watch_stop", "watch_short", "site_name", "WATCH_SITES", "WATCH_LOCK", "say_plain"},
          WATCH={"stop": None}, PAGE_WATCH={"next": 0}, log_error=lambda w: None)
ns["load_watches"] = lambda: json.loads(json.dumps(STORE))
ns["save_watches"] = lambda w: STORE.__setitem__(slice(None), w)
took = []
ns["watch_add"] = lambda what: took.append(what) or "WATCH"
for words, want in (("watch this for a condenser under 900 dollars", "a condenser under 900 dollars"), ("watch this page for my chemistry grade", "my chemistry grade"),
                    ("watch this page for a 2 year old car", "a 2 year old car"), ("watch this page for a week long cruise", None),
                    ("watch this search for new vans", "new vans"), ("watch the search results for vans", "vans"),
                    ("watch this for a new job", "a new job"), ("let me know when new jobs are posted here", "new jobs"),
                    ("tell me if there is a new grade on this page", "a new grade"), ("keep an eye on this page", ""),
                    ("let me know when something new shows up here", "")):
    took.clear(); ns["page_watch_command"](words, words)
    if want is None:
        print("   note: '%s' -> %s" % (words, took))
        continue
    check(f"understood: {words}", took == [want], took)
for words in ("watch this for a second", "watch this for an hour", "watch this page for half an hour", "watch this for a few more minutes",
              "watch this for the kids", "watch this for my mom", "keep an eye on the search", "tell me when new shoes get here",
              "watch this for ten minutes", "watch this for a couple of days"):
    took.clear(); r = ns["page_watch_command"](words, words)
    check(f"left alone: {words}", not took and r is None, (took, r))
one = {"id": "a", "url": "https://x.example/j", "title": "Plumber jobs", "what": "a plumber job", "paused": "", "last": 0, "next": 0}
for words, gone in (("stop watching the plumber", True), ("stop watching the plumber jobs", True), ("stop watching that one", True),
                    ("stop watching the plum", False), ("stop watching it", False), ("stop watching me", False), ("stop watching the job i did", False)):
    STORE[:] = [dict(one)]; ns["page_watch_command"](words, words)
    check(f"'{words}' {'ends' if gone else 'keeps'} the watch for a plumber job", (not STORE) == gone, STORE)

print("-- saved places")
files = {}
class Stored:
    def read_bytes(s):
        if "r" not in files: raise FileNotFoundError
        return files["r"]
    def write_bytes(s, b): files["r"] = b
ns = load({"load_readings", "save_reading", "readings_kept", "reading_latest", "say_plain"}, READINGS_FILE=Stored(), _sealed=lambda b, on: b,
          DATA_DIR=type("D", (), {"mkdir": lambda s, **k: None})(), log_error=lambda w: print("LOGGED", w, sys.exc_info()[1]))
ns["save_reading"]({"name": "My chapter", "key": "chap", "parts": ["a", "b"], "at": 1})
for k in range(25):
    ns["save_reading"]({"name": f"Page {k}", "key": f"p{k}", "parts": ["x"], "at": 0, "quick": True})
names = [r["name"] for r in ns["load_readings"]()]
check("25 'read this' pages: the chapter is kept, and only the newest two pages", names == ["My chapter", "Page 23", "Page 24"], names)
for k in range(30):
    ns["save_reading"]({"name": f"Doc {k}", "key": f"d{k}", "parts": ["x"], "at": 0})
names = [r["name"] for r in ns["load_readings"]()]
check("twenty other places are still kept, beside the two pages", len(names) == 22 and "Page 24" in names and names[-1] == "Doc 29", names)

print("-- the user's own browser: which tab is attached to, and two askers at once")
READING = {"getting": 0, "run": 1}
ns = load({"extension_link", "ExtensionBrowser", "watch_through_own", "front_is_site", "site_name", "WATCH_SITES"}, READING=READING,
          Browser=object, log_error=lambda w: print("   LOGGED", w, sys.exc_info()[1]))
sent = []
class Sock:
    def __init__(s):
        s.q = queue.Queue(); threading.Thread(target=s.run, daemon=True).start()
    def send(s, m): s.q.put(json.loads(m))
    def run(s):
        while True:
            m = s.q.get(); sent.append(m["method"])
            threading.Thread(target=s.answer, args=(m,), daemon=True).start()
    def answer(s, m):
        time.sleep(1.0 if m["method"] == "Network.loadNetworkResource" else 0.05)
        result = {"attach": {"title": "Jobs"}, "Runtime.evaluate": {"result": {"value": "https://jobs.acme.example/me"}},
                  "Page.getFrameTree": {"frameTree": {"frame": {"id": "f"}}},
                  "Network.loadNetworkResource": {"resource": {"success": True, "httpStatusCode": 200}}}.get(m["method"], {})
        ns["extension_link"]["replies"].put(json.dumps({"id": m["id"], "result": result}))
ns["extension_link"]["socket"] = Sock()
url, title = "https://jobs.acme.example/me", "Open positions for you"
for window, attaches in (("Bank - my account - Google Chrome", False), ("Google - Google Chrome", False), ("Acme.docx - Word", False),
                         ("Open positions for you - Google Chrome", True), ("My profile | Acme - Microsoft\u200b Edge", True)):
    sent.clear(); ns["front_title"] = lambda w=window: w
    got = ns["watch_through_own"](url, title)
    check(f"front window {window!r}: {'looked at' if attaches else 'no tab attached'}", ("attach" in sent) == attaches and bool(got) == attaches, sent)
ns["front_title"] = lambda: "Acme - Google Chrome"
sent.clear(); READING["getting"] = 1
check("while 'read this' is fetching, the watch does not attach", ns["watch_through_own"](url) is None and not sent, sent)
READING["getting"] = 0
out, took = {}, {}
def watch(): out["watch"] = ns["watch_through_own"](url)
def read():
    time.sleep(0.3); t = time.time()
    try:
        device = ns["ExtensionBrowser"](); out["read"] = device.call("Page.getFrameTree")
    except Exception as e:
        out["read"] = str(e)
    took["read"] = time.time() - t
sent.clear(); a, b = threading.Thread(target=watch), threading.Thread(target=read); a.start(); b.start(); a.join(60); b.join(60)
check("a watch and 'read this' at once: both get their answers, quickly", out.get("watch") and isinstance(out.get("read"), dict) and took["read"] < 5, (out, took))
last = len(sent) - 1 - sent[::-1].index("attach")
check("  and the watch does not let go of a tab taken after its own", "detach" not in sent[last:], sent)

print("-- a screen reading that breaks off, or is replaced by the plan notice")
def ask(look, limited_after=False, api_key="", genai=None):
    state = {"limited": False}
    ns = load({"read_screen_ask", "LIMIT_WORDS", "READ_SCREEN_ASK"}, provider="auto", find_claude=lambda: "claude", api_key=api_key, genai=genai,
              limited=lambda: state["limited"], plan_limit=lambda t: False, add_usage=lambda *a: None, log_error=lambda w: None)
    def claude_look(prompt, png, timeout=150, on_text=None, model=None):
        return look(on_text, state)
    ns["claude_look"] = claude_look
    said = []
    return ns["read_screen_ask"](b"", said.append, lambda: False), "".join(said)
def whole(on, state):
    on("One sentence. "); on("Two."); return 0, "One sentence. Two.", ""
check("a whole answer is whole", ask(whole) == (("One sentence. Two.", True), "One sentence. Two."), ask(whole))
def short(on, state):
    on("One sentence. "); return 0, "One sentence. And the rest of it.", ""
check("an end that did not come piece by piece is still handed on", ask(short)[0][1] and "rest of it" in ask(short)[1], ask(short))
def broke(on, state):
    on("One sentence. "); raise subprocess.TimeoutExpired("claude", 90)
check("a call that timed out half way is not whole", ask(broke)[0] == ("One sentence.", False), ask(broke))
def failed(on, state):
    on("One sentence. Two is cut o"); return 1, "", "error"
check("a call that failed half way is not whole", ask(failed)[0][1] is False, ask(failed))
def notice(on, state):
    on("You've hit your "); on("limit. It resets 3pm."); state["limited"] = True; return 1, "", "out"
check("the plan notice is never handed on", ask(notice) == (("", False), ""), ask(notice))
def about(on, state):
    on("You've hit your limit. "); on("That is what the sign said."); return 0, "You've hit your limit. That is what the sign said.", ""
check("a screen that really says so is read", ask(about)[0][1] and "sign said" in ask(about)[1], ask(about))
print("%d/%d END" % (sum(ok), len(ok)))
