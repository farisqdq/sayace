"""The review's fixes on the real app under Wine: hello keeps a call open, "Talk key: hold" taps and notes, the list of voices."""
import os, time, threading, json, wave
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "door_watch", "wake_watch"): ns[n] = lambda *a, **k: None
ok = []
OUT = "Z:" + "\\home\\user\\screen-answer\\build\\r\\shots\\"
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, ascii(extra)[:400], flush=True)
class Talk:
    def ask(s, message, model, timeout, on=None): return {"result": "Fine."}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["claude_talk_ready"] = lambda *a: None; ns["chat_name"] = lambda *a: None
KEY = [False]; LOUD = [False]; HEARD = ["what is the weather like"]
ns["talk_key_down"] = lambda: KEY[0]
class Mic:
    def __init__(s): s.opened = s.start = time.time()
    def listen(s):
        now = time.time() - s.start
        return now, (8000 if LOUD[0] and int(now * 20) % 6 else 60)
    def stop(s): pass
    def close(s): pass
    def go_on(s, at): s.start = time.time()
    def since(s, at): return bytes(32000)
    def save(s, path):
        with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\x00\x20\x00\xe0" * int(8000 * (time.time() - s.start + 1)))
    @property
    def fresh(s): return time.time()
ns["open_microphone"] = lambda name: Mic()
real_words = ns["ear_words"]
def words(sound, **k):
    if ns["talk_foreign"]() and ns["CALL"]["on"]: return real_words(sound, **k)
    return HEARD[0]
ns["ear_words"] = words
ns["ear_ask"] = lambda *a, **k: HEARD[0]
ns["phone_words"] = lambda data: ns["ear_words"](data)
ns["hear"] = lambda path: ns["ear_words"](b"")
ns["hear_here"] = lambda path: ns["ear_words"](b"")
def drive():
    try:
        e = time.time() + 40
        while not ns["box_ref"] and time.time() < e: time.sleep(.2)
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; CALL = ns["CALL"]
        o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", talk_key="press",
                 talk_language="en", voice_name="jenny_dioco")
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def ui(f):
            got, done = [], threading.Event()
            def go():
                try: got.append(f())
                except Exception as error: got.append(error)
                done.set()
            root.after(0, go); done.wait(15); return got[0] if got else None
        def press(): root.after(0, lambda: box.handle("talk", None))
        def open_call():
            press(); wait(lambda: CALL["on"], 8); time.sleep(1.8)
        def close():
            if CALL["on"]: root.after(0, box.end_call)
            time.sleep(1.5)
        def tap_time():
            open_call(); t = time.time(); press(); wait(lambda: not CALL["on"], 6); d = time.time() - t; time.sleep(1.2); return d
        a = tap_time(); o["talk_key"] = "hold"; b = tap_time()
        check("tap to hang up: press mode %.2fs, hold mode %.2fs" % (a, b), b < a + 0.3)
        open_call(); KEY[0] = True; press(); time.sleep(0.2); KEY[0] = False; t = time.time(); wait(lambda: not CALL["on"], 4)
        check("a 0.2s tap hangs up %.2fs after the key comes up" % (time.time() - t), not CALL["on"] and time.time() - t < 0.4); close()
        open_call(); KEY[0] = True; press(); time.sleep(0.45); KEY[0] = False; time.sleep(1.5)
        check("a 0.45s press is a short hold: the call stays, no note is left", CALL["on"] and "Holding" not in box.call_note, (CALL["on"], box.call_note if CALL["on"] else ""))
        KEY[0] = True; press(); time.sleep(0.6); shown = box.call_note
        check("the note is up 0.6s into a hold", shown.startswith("Holding"), shown)
        time.sleep(0.3); KEY[0] = False; time.sleep(0.5)
        check("and gone 0.5s after letting go", CALL["on"] and "Holding" not in box.call_note, (CALL["on"], box.call_note))
        close(); KEY[0] = True; press(); time.sleep(1.0); KEY[0] = False
        check("a call opened by holding, nothing said: letting go ends it", wait(lambda: not CALL["on"], 6)); close(); o["talk_key"] = "press"
        for code, hello in (("it", "Ciao!"), ("cs", "Ahoj."), ("fr", "Salut !"), ("pl", "Cze\u015b\u0107!")):
            o["talk_language"] = code; HEARD[0] = hello
            ns["ear_words"] = lambda sound, hello=hello, **k: ns["talk_word"](hello)
            open_call(); LOUD[0] = True; time.sleep(.8); LOUD[0] = False; time.sleep(3.5)
            check("saying hello (%s) keeps the call open" % code, CALL["on"] and ns["talk_foreign"]() and any(hello[:3] in str(i.get("text")) for i in box.chat_log),
                  (CALL["on"], [str(i.get("text")) for i in box.chat_log][-3:]))
            close()
        ns["ear_words"] = words; o["talk_language"] = "en"
        # the list of voices
        GOT, HOLD = [], threading.Event()
        def fetch(files, told):
            GOT.append(files[0][3]); told(45); HOLD.wait(20); raise ConnectionResetError("x")
        ns["fetch_checked"] = fetch; ns["speak"] = lambda t, *a: None
        real_here = ns["file_here"]
        ns["file_here"] = lambda n: ("jenny" in n or "alan" in n or "ggml" in n) or (False if n.startswith("en_") else real_here(n))
        ns["speech_ready"] = lambda: True
        def walk(w):
            for c in w.winfo_children():
                yield c
                yield from walk(c)
        def texts(): return ui(lambda: [str(c.cget("text")) for c in walk(box.settings) if "text" in c.keys()])
        def click(value, after=None):
            def go():
                seen = after is None
                for c in walk(box.settings):
                    if "text" not in c.keys(): continue
                    if str(c.cget("text")) == after: seen = True
                    elif seen and str(c.cget("text")) == value:
                        c.event_generate("<Button-1>"); return True
                return False
            done = ui(go); time.sleep(0.8); return done
        ui(lambda: (setattr(box, "settings_page", "Voice"), box.build_settings(), box.open_settings())); time.sleep(1.2)
        check("closed: one Voice row and no list", "Jenny, Irish woman" in texts() and "Alan, British man" not in texts(), texts()[:60])
        check("pressing it opens the list", click("Jenny, Irish woman"))
        seen = texts()
        check("all seven voices, what each press does", all(f"{v[0]}, {v[1]}" in seen for v in ns["VOICES"].values()) and seen.count("In use") == 1
              and "Use" in seen and seen.count("Get (63 MB)") == 5, seen)
        def scroll():
            root.update_idletasks()
            rows = [c for c in walk(box.find_sheet) if "text" in c.keys() and str(c.cget("text")) == "Press to choose another one."]
            ns["find_scroll"](box, step=rows[0].winfo_rooty() - box.find_sheet.master.winfo_rooty() - 40)
        ui(scroll); time.sleep(0.3); at = box.find_offset
        ui(lambda: box.build_settings()); time.sleep(0.6)
        check("the page stays where it was scrolled when it is drawn again", at > 0 and box.find_offset == at, (at, box.find_offset))
        ui(lambda: (root.update_idletasks(), ns["ImageGrab"].grab().save(OUT + "voice_list.png")))
        check("Cori picked", click("Get (63 MB)", after="Cori, British woman"))
        check("the row shows the download", any("Getting Cori" in t for t in texts()), texts())
        HOLD.set(); time.sleep(2.0); HOLD.clear()
        click("Jenny, Irish woman"); GOT.clear()
        check("after a failed download any other voice can be picked: Joe", click("Get (63 MB)", after="Joe, American man") and GOT and "joe" in GOT[0], GOT)
        HOLD.set(); time.sleep(1.5); GOT.clear()
        click("Jenny, Irish woman")
        check("and back to Alan in one go, nothing fetched", click("Use", after="Alan, British man") and o["voice_name"] == "alan" and not GOT, (o["voice_name"], GOT))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
