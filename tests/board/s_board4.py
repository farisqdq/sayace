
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
        def idle(): return not busy.is_set() and not ns["auto_running"]
        ns["BOARD_CAMERA_KEEP"] = 3.0
        CAM = {"opens": 0, "closes": 0}
        real = ns["board_camera_open"], ns["board_camera_grab"], ns["board_camera_close"]
        ask = {"n": 0}
        class Small:
            def ask(s, message, model, timeout, on=None):
                content = json.loads(message)["message"]["content"]; ask["n"] += 1
                time.sleep(.6)
                return {"result": '```json\n{"name": "BUSY Bar", "say": "That is a BUSY Bar, a little sign that says you are busy.", "box": [0.2, 0.33, 0.8, 0.71], "sure": true}\n```'}
            def rest(s): pass
        ns["claude_small"] = Small()
        # ---- the real camera code on a PC with no camera
        o.update(camera=True, camera_ok=True)
        fresh(); typed("what am I holding"); check("no camera: plain words with what to do", wait(lambda: has("camera") and done() and ("Plug" in B["run"]["status"] or "Camera" in B["run"]["status"]), 12), (B["run"] and B["run"]["status"], box.chat_log[-2:]))
        print("   ", B["run"]["status"], flush=True)
        # ---- a stand-in camera: dark frames first, as a camera does
        state = {"at": 0}
        def copen(): time.sleep(.3); CAM["opens"] += 1; state["at"] = time.time(); return 1
        def cgrab(w): return Image.new("RGB", (1280, 800), "#050505") if time.time() - state["at"] < .35 else gadget()
        def cclose(w): CAM["closes"] += 1
        ns["board_camera_open"], ns["board_camera_grab"], ns["board_camera_close"] = copen, cgrab, cclose
        o.update(camera_ok=False)
        fresh(); typed("what am I holding")
        check("the first time it asks", wait(lambda: has("Can I use your camera when you say look at this?") and B["ask"] is not None, 6) and CAM["opens"] == 0, box.chat_log[-2:])
        typed("no"); check("no: left alone", wait(lambda: has("leave the camera alone"), 6) and CAM["opens"] == 0 and o["camera"] is False, box.chat_log[-2:])
        typed("what am I holding"); check("and says it is off, with where to turn it on", wait(lambda: has("The camera is off. Turn it on in Settings, Voice."), 6) and CAM["opens"] == 0)
        o.update(camera=True, camera_ok=False)
        fresh(); typed("what am I holding"); wait(lambda: B["ask"] is not None, 6); typed("yes")
        check("yes: it looks", wait(lambda: B["win"] is not None and B["run"]["kind"] == "camera", 8) and o["camera_ok"] is True, box.chat_log[-2:])
        check("a Camera on sign shows", wait(lambda: B["sign"] is not None, 5))
        check("says what it is", wait(lambda: done() and has("That is a BUSY Bar"), 12), box.chat_log[-2:]); run = B["run"]
        print("   first look", {k: round(v, 2) for k, v in run["timing"].items()}, flush=True)
        check("the dark first frames are not used", run["hero"] is not None and max(run["hero"].resize((8, 8)).convert("L").getdata()) > 60)
        check("the object's box is kept and drawn", run["box"] == (0.2, 0.33, 0.8, 0.71) and run["subject"] == "BUSY Bar", (run["box"], run["subject"]))
        check("no picture left on disk", not (ns["DATA_DIR"] / "camera.bmp").exists())
        typed("what am I holding"); check("a second look", wait(lambda: B["run"] is not run and done(), 10))
        print("   second look", {k: round(v, 2) for k, v in B["run"]["timing"].items()}, flush=True)
        check("is quick: the camera was kept open", CAM["opens"] == 1 and B["run"]["timing"]["picture"] < 0.3, (CAM, B["run"]["timing"]))
        check("the camera is let go after a while, and the sign goes", wait(lambda: CAM["closes"] == 1 and B["sign"] is None, 10), (CAM, B["sign"]))
        typed("look it up"); check("then look it up uses what was seen", wait(lambda: B["run"]["kind"] == "look", 8) and B["run"]["subject"] == "BUSY Bar" and B["run"]["box"] is not None, B["run"]["subject"])
        check("and fills", wait(done, 30) and "price" in B["run"]["cards"])
        ui(ns["board_close"])
        # ---- only when asked
        fresh(); n = CAM["opens"]
        check("look at this with no call is not the camera", ns["board_command"]("look at this", "look at this") is None and CAM["opens"] == n)
        out = []
        def phone():
            threading.current_thread().phone = False; out.append(ns["board_command"]("what am i holding", "what am I holding"))
        threading.Thread(target=phone).start(); wait(lambda: out, 5); check("never from the phone", out == [None] and CAM["opens"] == n, out)
        # ---- in a call
        o["voice_reply"] = True; ui(lambda: box.start_call()); call = ns["CALL"]["id"]; time.sleep(.5)
        def talk(t):
            ns["CALL"]["turns"] += 1; ui(lambda: box.call_said(call, t))
        spoken.clear(); t = time.time(); talk("look at this")
        check("in a call: look at this uses the camera", wait(lambda: B["win"] is not None, 8), box.chat_log[-2:]); print("   words to board %.3f" % (time.time() - t), flush=True)
        check("says Let me see at once, then what it is", wait(lambda: any(s[1] == "Let me see." for s in spoken), 4) and wait(lambda: any("BUSY Bar" in s[1] for s in spoken), 10), spoken)
        time.sleep(1.5)
        check("the call window is above the board and nothing is under it", ui(lambda: box.call_panel.winfo_viewable()) and B["win"].strip is not None, B["win"].strip)
        spoken.clear(); t = time.time(); talk("why don't you look it up")
        check("Checking at once", wait(lambda: spoken and spoken[0][1] in ns["BOARD_CHECKING"], 4), spoken)
        check("the lines are said one by one", wait(lambda: sum(1 for s in spoken if s[1] not in ns["BOARD_CHECKING"]) >= 3, 20), [s[1] for s in spoken])
        print("   first line said %.2f s after the words" % (next((s[0] for s in spoken if "handheld" in s[1]), t) - t), flush=True)
        check("the card a line belongs to lights", any(s[2] == "price" for s in spoken) and any(s[2] == "good_bad" for s in spoken), [(s[1][:20], s[2]) for s in spoken])
        wait(done, 20); time.sleep(3)
        settled(); r = rects(); strip = B["win"].strip
        check("no card under the call window", not [k for k, A in r.items() if A[0] < strip[2] and strip[0] < A[2] and A[1] < strip[3] and strip[1] < A[3]], (strip, r))
        check("and no overlap", not clean(), clean()[:3])
        # talking over it
        SPEAKTIME["s"] = 2.0; spoken.clear(); talk("look up the Steam Deck")
        wait(lambda: any("handheld" in s[1] for s in spoken), 15); n = len(spoken)
        ns["CALL"]["turns"] += 1; ns["speaking"].kill()  # as barge in does
        time.sleep(4); check("talking over it stops the speaking and leaves the board up", len(spoken) == n and B["win"] is not None, [s[1] for s in spoken])
        mode("slow"); talk("look up the Steam Deck"); wait(lambda: B["run"]["say"] and not B["run"]["done"], 10); talk("stop")
        check("stop in a call ends the look-up", wait(done, 5) and B["run"]["cancel"].is_set() and B["win"] is not None, B["run"]["status"])
        mode("good"); talk("close that"); check("close that in a call", wait(lambda: B["win"] is None, 8) and ns["CALL"]["on"])
        # ---- less motion
        ns["board_motion"] = lambda: False; talk("look up the Steam Deck"); wait(lambda: B["win"] is not None and done(), 25); time.sleep(3)
        check("with less motion nothing slides", B["win"] is not None and len(B["win"].items) > 6 and ui(lambda: all(v["at"] == v["to"] for v in B["win"].items.values())))
        ui(lambda: box.end_call()); ui(ns["board_close"])
        # ---- settings and the list of things to say
        o["camera"] = True; ui(box.build_settings)
        check("what can I say lists three", sum(p[2] in ("look it up", "what am I holding", "brainstorm ideas for a party") for p in ns["SAYINGS"]) == 3)
        check("camera setting loads", "camera" in ns["options"] and isinstance(ns["options"]["camera"], bool))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
