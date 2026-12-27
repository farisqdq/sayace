# The Settings rows for the voice and the Talk key, and commands in other languages, under Wine.
import os, time, threading, json, re, subprocess, wave, array, queue, io
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "door_watch", "wake_watch"): ns[n] = lambda *a, **k: None
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else ascii(extra)[:500], flush=True)
ASKED = []
class Talk:
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"]; ASKED.append(t); heard = t.split("The user says: ")[1]
        answer = "LANG:es" if "SWITCH" in heard else "الطقس جميل اليوم، لا توجد أمطار." if "Arabic" in t else "Claro, hoy hace muy buen tiempo, no va a llover."
        for i in range(0, len(answer), 6): on and on(answer[i:i + 6])
        return {"result": answer}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["claude_talk_ready"] = lambda *a: None; ns["chat_name"] = lambda *a: None
SAYS = {"ar": ["ما هو الطقس اليوم في المدينة", "أريد أن أعرف الساعة الآن", "ذكرني أن أتصل بأمي غدا", "افتح البريد الإلكتروني من فضلك", "كم عدد أيام السنة"],
        "es": ["qué tiempo hace hoy en la ciudad", "quiero saber qué hora es ahora", "recuérdame llamar a mi madre mañana", "abre el correo electrónico por favor", "cuántos días tiene un año"]}
def words_right(want, got):
    import difflib
    a, b = ns["plain_words"](want).split(), ns["plain_words"](got).split()
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()), len(a)
def make(base, text, path):
    out = path + ".raw.wav"
    subprocess.run([str(ns["SPEECH_DIR"] / "piper" / "piper.exe"), "--model", str(ns["SPEECH_DIR"] / (base + ".onnx")), "--output_file", out],
                   input=(text + "\n").encode("utf-8"), capture_output=True, timeout=40)
    with wave.open(out, "rb") as w: rate, data = w.getframerate(), array.array("h", w.readframes(w.getnframes()))
    n = int(len(data) * 16000 / rate); small = array.array("h", (data[min(len(data) - 1, int(i * rate / 16000))] for i in range(n)))
    pad = bytes(16000); ns["wav_store"](path, pad + small.tobytes() + pad)
    return (pad + small.tobytes() + pad)
def drive():
    try:
        e = time.time() + 40
        while not ns["box_ref"] and time.time() < e: time.sleep(.2)
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o = ns["options"]
        o.update(voice_reply=False, wake=False, safe=False, voice_name="alan", talk_language="en", voice_speed="fast", talk_key="press")
        def ui(f):
            got, done = [], threading.Event()
            def go():
                try: got.append(f())
                except Exception as error: got.append(error)
                done.set()
            root.after(0, go); done.wait(15); return got[0] if got else None
        def texts(w):
            out = []
            for c in w.winfo_children():
                try: out.append((c, str(c.cget("text"))))
                except Exception: pass
                out += texts(c)
            return out
        ui(lambda: (setattr(box, "settings_page", "Voice"), box.build_settings(), box.open_settings())); time.sleep(1)
        seen = [t for _, t in ui(lambda: texts(box.settings))]
        check("Settings has the Talk key row", "Talk key" in seen and "Press once" in seen, seen[:40])
        check("Settings has the Voice row beside the speed row", "Voice" in seen and "Alan, British man" in seen and "Speaking speed" in seen, seen)
        for said in ("توقف", "مرحبا كيف حالك", "你好", "¿Qué hora es?", "open the Spanish homework folder", "speak to Jenny about the essay", "how do you say hello in French"):
            got = ui(lambda said=said: ns["quick_command"](said)) if "open" not in said else ns["voice_command"](said)
            check("not a voice or language command: " + ascii(said), got is None, got)
        for said, speed in (("talk slower", "normal"), ("talk slower", "slow"), ("talk faster", "normal")):
            line = ui(lambda: ns["quick_command"](said)); check("quick command " + said + " -> " + speed, o["voice_speed"] == speed and line, (line, o["voice_speed"]))
        line = ui(lambda: ns["quick_command"]("use Jenny's voice")); check("quick command use Jenny's voice", o["voice_name"] == "jenny_dioco" and "how I sound" in str(line), line)
        line = ui(lambda: ns["quick_command"]("speak Spanish")); check("quick command speak Spanish", o["talk_language"] == "es" and line == ns["LANGUAGES"]["es"][5], line)
        line = ui(lambda: ns["quick_command"]("speak English again")); check("and back", o["talk_language"] == "en", line)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
