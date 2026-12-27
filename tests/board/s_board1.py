
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\screen-answer\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "door_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
def steady(box):
    import sys, traceback
    main = threading.main_thread().ident; last = [time.time()]
    def beat(): last[0] = time.time(); box.root.after(50, beat)
    e = time.time() + 40
    while time.time() < e:
        try: box.root.after(0, beat); break
        except RuntimeError: time.sleep(.5)
    def watch():
        told = 0
        while True:
            time.sleep(.1)
            if time.time() - last[0] > .7 and time.time() - told > 3: told = time.time(); print("   window busy:", "".join(traceback.format_stack(sys._current_frames()[main])[-4:]), flush=True)
    threading.Thread(target=watch, daemon=True).start()


whole = []; MOVE = {"wait": .4, "started": 0}; jobs = []; asks = []; ANS = {"boom": False}
def fake_move(client, config, png, ask):
    MOVE["started"] += 1; end = time.time() + MOVE["wait"]
    while time.time() < end: time.sleep(.02)
    job = re.search(r"Job: (.*)", ask)[1]; jobs.append(job); whole.append(ask); return {"action": "done", "note": "Did " + job}, "claude"
ns["task_move"] = fake_move
class Talk:
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]; asks.append(t); time.sleep(.3)
        if ANS["boom"]: raise SystemError("boom")
        return {"result": "JOB" if "job please" in t else "Answer to " + t}
    def rest(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError()); ns["chat_name"] = lambda *a: None
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
ns["claude_talk_ready"] = lambda *a: None
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
ns["ScreenDevice"] = Dev; ns["let_go"] = lambda b: None

import subprocess, sys, types, io, http.server, socket
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "Z:\\usr\\share\\fonts\\opentype\\inter\\"
ns["board_font_file"] = lambda bold: FONTS + ("Inter-SemiBold.otf" if bold else "Inter-Regular.otf")
real_popen = subprocess.Popen
STARTED = []
def popen(command, *a, **k):
    if isinstance(command, list) and command and command[0] == "claude":
        STARTED.append(command)
        command = [sys.executable, os.path.join(HERE, "s_fake_claude.py")] + command[1:]
    return real_popen(command, *a, **k)
shim = types.SimpleNamespace(**{k: getattr(subprocess, k) for k in dir(subprocess) if not k.startswith("__")}); shim.Popen = popen
ns["subprocess"] = shim
def mode(m): open(os.path.join(HERE, "s_mode.txt"), "w").write(m)
mode("good")
# the camera and the gadget
def gadget(w=1280, h=800):
    image = Image.new("RGB", (w, h), "#2a2d33"); d = ImageDraw.Draw(image)
    for x in range(0, w, 64): d.line((x, 0, x, h), fill="#3a3f47", width=2)
    for y in range(0, h, 64): d.line((0, y, w, y), fill="#3a3f47", width=2)
    d.rounded_rectangle((270, 290, 1010, 560), 60, fill="#e8e4da"); d.rounded_rectangle((310, 330, 900, 520), 30, fill="#111214")
    d.text((350, 355), "BUSY 13:14", font=ImageFont.truetype(FONTS + "Inter-Bold.otf", 110), fill="#ff4438"); d.ellipse((925, 390, 990, 455), fill="#ff6a3d")
    return image
def png(image, fmt="PNG"):
    held = io.BytesIO(); image.save(held, fmt); return held.getvalue()
def shot(colour, label):
    image = Image.new("RGB", (900, 600), colour); d = ImageDraw.Draw(image)
    d.rounded_rectangle((180, 150, 720, 450), 40, fill="#141517"); d.text((240, 270), label, font=ImageFont.truetype(FONTS + "Inter-Bold.otf", 60), fill="#eeeae0")
    return png(image, "JPEG")
BOMB = png(Image.new("1", (12000, 12000)))
SERVED = []
class Pages(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def send(s, body, kind="text/html", code=200, extra=()):
        s.send_response(code)
        for k, v in extra: s.send_header(k, v)
        s.send_header("Content-Type", kind); s.send_header("Content-Length", str(len(body))); s.end_headers(); s.wfile.write(body)
    def do_GET(s):
        p = s.path; SERVED.append((p, s.headers.get("User-Agent")))
        try:
            if p.startswith("/api/rest_v1/page/summary/"):
                if "Steam%20Deck" not in p: return s.send(b"{}", "application/json", 404)
                return s.send(json.dumps({"type": "standard", "title": "Steam Deck", "extract": "The Steam Deck is a handheld gaming computer developed by Valve. It runs SteamOS.",
                    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Steam_Deck"}}, "thumbnail": {"source": "https://good.test/wiki.jpg", "width": 320}}).encode(), "application/json")
            if p.startswith("/rss/search"): return s.send(b"<rss><channel><item><title>Steam Deck gets a big update</title><link>https://good.test/page3</link></item><item><title>Weather today</title><link>https://good.test/page4</link></item><item><title>Steam Deck unsafe</title><link>javascript:alert(1)</link></item></channel></rss>", "application/rss+xml")
            if p == "/wiki.jpg": return s.send(png(gadget(), "JPEG"), "image/jpeg")
            if p.startswith("/page"):
                return s.send(('<html><head><meta property="og:image" content="/img%s.jpg"></head><body>x</body></html>' % p[5:]).encode())
            if p == "/img1.jpg": return s.send(shot("#4a5a6e", "REVIEW"), "image/jpeg")
            if p == "/img2.jpg": return s.send(shot("#6e4a4a", "IN THE BOX"), "image/jpeg")
            if p == "/img3.jpg": return s.send(shot("#4a6e55", "ON A DESK"), "image/jpeg")
            if p == "/img4.jpg": return s.send(shot("#5e4a6e", "PORTS"), "image/jpeg")
            if p == "/bad1": return s.send(os.urandom(300000))
            if p == "/bad2": return s.send(b'<meta property="og:image" content="/bomb.png">')
            if p == "/bad3": return s.send(b'<meta property="og:image" content="/redir.png">')
            if p == "/bad4": return s.send(b'<meta property="og:image" content="/notapicture.png">')
            if p == "/bomb.png": return s.send(BOMB, "image/png")
            if p == "/redir.png": return s.send(b"", code=302, extra=[("Location", "https://127.0.0.1/secret")])
            if p == "/notapicture.png": return s.send(os.urandom(5000), "image/png")
            if p == "/lan": return s.send(b"", code=302, extra=[("Location", "https://192.168.1.1/admin")])
            if p == "/local": return s.send(b"", code=302, extra=[("Location", "https://localhost/admin")])
            if p == "/plain": return s.send(b"", code=302, extra=[("Location", "http://good.test/page1")])
            if p == "/big": return s.send(b"x" * 7_000_000, "image/png")
            if p == "/slow":
                time.sleep(9); return s.send(b"late")
            if p == "/secret": return s.send(b"SECRET")
            s.send(b"no", code=404)
        except OSError:
            pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages); server.daemon_threads = True
threading.Thread(target=server.serve_forever, daemon=True).start()
import http.client
real_public = ns["board_public"]
def public(host, port=443):
    return ["127.0.0.1"] if host in ("good.test", "en.wikipedia.org", "news.google.com") else real_public(host, port)
ns["board_public"] = public
ns["board_connect"] = lambda host, port, address, timeout: http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=timeout)
opened = []
import webbrowser; webbrowser.open = lambda url, *a, **k: opened.append(url)
spoken = []; SPEAKTIME = {"s": 0.7}
class Fake:
    def __init__(s, t): s.until = time.time() + t; s.stopped = False; s.returncode = 0
    def poll(s): return None if time.time() < s.until and not s.stopped else 0
    def kill(s): s.stopped = True
def speak(text, rest=False):
    spoken.append((time.time(), str(text), (ns["BOARD"]["run"] or {}).get("lit"))); ns["speaking"] = Fake(SPEAKTIME["s"])
ns["speak"] = speak

def drive():
    try:
        started = time.time()
        while not ns["box_ref"] and time.time() - started < 40: time.sleep(.2)
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]
        o.update(voice_reply=True, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", job_ears=False)
        ns["provider"] = "claude"; busy = ns["busy"]; B = ns["BOARD"]
        def ui(f):
            done = threading.Event(); out = []
            def go(): out.append(f()); done.set()
            root.after(0, go); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        def heard(t): ui(lambda: box.heard(t))
        def said(t): return any(i.get("text") == t for i in box.chat_log)
        def has(t): return any(t in str(i.get("text")) for i in box.chat_log)
        def up(): return B["win"] is not None and bool(ui(lambda: B["win"] is not None and B["win"].window.winfo_viewable()))
        def done(): return B["run"] and B["run"]["done"]
        def rects():
            def go():
                win = B["win"]; return {k: win.canvas.bbox(v["id"]) for k, v in win.items.items()}
            return ui(go)
        def clean():
            r = rects(); keys = list(r); bad = []
            w, h = B["win"].width, B["win"].height
            for i, a in enumerate(keys):
                A = r[a]
                if A[0] < -1 or A[1] < -1 or A[2] > w + 1 or A[3] > h + 1: bad.append((a, A))
                for b in keys[i + 1:]:
                    C = r[b]
                    if A[0] < C[2] - 1 and C[0] < A[2] - 1 and A[1] < C[3] - 1 and C[1] < A[3] - 1: bad.append((a, b, A, C))
            return bad
        def settled():
            return wait(lambda: ui(lambda: all(v["at"] == v["to"] for v in B["win"].items.values())), 5)
        def beat():
            try: return float(open(os.path.join(HERE, "s_beat.txt")).read())
            except (OSError, ValueError): return 0
        def fresh():
            ui(lambda: (box.new_chat(), ns["board_close"](job=True))); B["run"] = None; B["seen"] = None; spoken.clear(); opened.clear()
        # ---- opening, filling, the chat
        t = time.time(); typed("look up the Steam Deck")
        opened_ok = wait(lambda: B["win"] is not None, 3); first = time.time() - t
        check("typed: the board opens within 0.3 s", opened_ok and first < 0.3, first); print("   open %.3f s" % first, flush=True)
        check("it is on screen and fills the monitor", up() and ui(lambda: (B["win"].window.winfo_width(), B["win"].window.winfo_height())) == (1280, 800))
        check("name and a status at once", ui(lambda: "head" in B["win"].items and "close" in B["win"].items))
        check("Checking. goes in the chat for typed words", wait(lambda: any(i.get("text") in ns["BOARD_CHECKING"] for i in box.chat_log), 3), box.chat_log)
        check("done", wait(done, 30), B["run"] and B["run"]["timing"]); run = B["run"]
        print("   timing", {k: round(v, 2) for k, v in run["timing"].items()}, flush=True)
        check("cards came: price, facts, chart, good_bad, note, sources, wiki", all(k in run["cards"] for k in ("price", "facts", "chart", "good_bad", "note", "sources", "wiki")), list(run["cards"]))
        check("a price with no address is left out, a chart with none too", [r["name"] for r in run["cards"]["price"]["rows"]] == ["Valve", "Amazon"] and run["cards"]["chart"]["title"] == "Battery")
        check("only https sources", [r["name"] for r in run["cards"]["sources"]["rows"]] == ["Valve", "Guide"])
        check("control characters are taken out", not any(c in run["cards"]["note"]["text"] for c in "\x1b\u202e"), run["cards"]["note"]["text"])
        check("the full answer is not read twice", not any("repeat" in s[0] for s in run["say"]), run["say"])
        check("a picture in the middle, extra pictures around", wait(lambda: run["hero"] is not None and any(k.startswith("photo") for k in run["cards"]), 8), list(run["cards"]))
        check("Wikipedia asked with the plain name Ace/1.0", any("summary/Steam%20Deck" in p and ua == "Ace/1.0" for p, ua in SERVED), SERVED[:3])
        check("headlines about it come in, others and unsafe links are left out", "news" in run["cards"] and [r["name"] for r in run["cards"]["news"]["rows"]] == ["Steam Deck gets a big update"], run["cards"].get("news"))
        check("the chat has the summary and the links with names", wait(lambda: has("Links:") and has("- Valve, from good.test: https://good.test/page1") and has("handheld gaming"), 6), box.chat_log[-1:])
        a, prompt = json.load(open(os.path.join(HERE, "s_args.txt")))
        check("claude gets only web search and fetch, haiku, strict", a[a.index("--tools") + 1] == "WebSearch,WebFetch" and a[a.index("--allowedTools") + 1] == "WebSearch,WebFetch" and "--strict-mcp-config" in a and a[a.index("--model") + 1] == "haiku" and a[a.index("--max-turns") + 1] == "8", a)
        time.sleep(1); settled()
        check("cards on screen never overlap or leave it", not clean(), clean()[:4]); print("   shown", sorted(rects()), flush=True)
        check("typed words are not read aloud", not spoken, spoken)
        # ---- follow ups
        typed("how much is it"); check("how much is it", wait(lambda: has("$549 at Valve. $579 at Amazon."), 4), box.chat_log[-2:])
        check("the price card lights", wait(lambda: B["run"]["lit"] == "price", 2))
        typed("show me the reviews"); check("show me the reviews", wait(lambda: has("People like: Great screen; Huge library. Not so much: Heavy."), 4), box.chat_log[-2:])
        typed("open the first one"); check("open the first one opens a link and closes the board", wait(lambda: opened == ["https://good.test/page1"] and B["win"] is None, 4), (opened, B["win"]))
        typed("how much is it"); check("still answered from memory once closed", wait(lambda: sum("$549 at Valve" in str(i.get("text")) for i in box.chat_log) == 2, 4), box.chat_log[-2:])
        typed("show the board again"); check("show the board again", wait(up, 8), (box.chat_log[-3:], B["win"], B["run"]["reply"]))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
