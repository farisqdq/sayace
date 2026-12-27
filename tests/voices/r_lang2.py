# Real Piper voices and the real speech model for many languages, under Wine: voice switch, then calls in Arabic and Spanish.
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
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; CALL = ns["CALL"]
        o.update(voice_reply=True, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", voice_name="alan", talk_language="en", ears="auto", voice_speed="fast")
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        D = str(ns["DATA_DIR"])
        check("speech tools here", ns["speech_ready"](), ns["speech_state"])
        for code, base in (("ar", "ar_JO-kareem-medium"),):
            sounds = [make(base, text, D + "\\t_%s%d.wav" % (code, i)) for i, text in enumerate(SAYS[code])]
            stop, bye = ns["LANGUAGES"][code][3].split("|")[0], ns["LANGUAGES"][code][4].split("|")[0]
            extra = [make(base, stop, D + "\\t_stop.wav"), make(base, bye, D + "\\t_bye.wav")]
            got_line = ns["switch_language"](code); check(code + ": switched, sentence in the language", got_line == ns["LANGUAGES"][code][5] and ns["talk_language"]() == code, got_line)
            CALL.update(on=True, muted=False, voice=True, began=time.time(), active=time.time())
            t = time.time(); ns["big_ear_warm"](); print("   %s: model loaded in %.1fs" % (code, time.time() - t), flush=True)
            check(code + ": the many-language model is loaded, not the bigger English one", ns["many_box"]["proc"] and ns["many_box"]["proc"].poll() is None and not ns["big_box"]["proc"])
            right = total = 0; took = []
            for text, sound in zip(SAYS[code], sounds):
                t = time.time(); got = ns["phone_words"](sound); took.append(time.time() - t); r, n = words_right(text, got); right += r; total += n
                print("   said:", ascii(text), "\n   got: ", ascii(got), "%d/%d %.1fs for %.1fs of sound" % (r, n, took[-1], len(sound) / 32000), flush=True)
            print("   %s WORDS %d of %d; hearing %.1f to %.1fs, middle %.1fs" % (code, right, total, min(took), max(took), sorted(took)[len(took) // 2]), flush=True)
            check(code + ": most words right", right >= 0.6 * total, (right, total))
            got = [ns["phone_words"](x) for x in extra]; check(code + ": the stop word is heard as stop", ns["bare_words"](got[0]) == "stop", got[0]); check(code + ": goodbye is heard as goodbye", ns["call_control"](got[1]) == "hang up", got[1])
            # a whole turn: the recording goes to ear_mind, the question to the quick model, and the answer is said as it is written
            box.call_panel = type("P", (), {"destroy": lambda s: None})(); box.call_thinking = False; box.call_queue = []
            pieces = queue.Queue(); done = threading.Event(); threading.Thread(target=ns["ear_mind"], args=(pieces, done.is_set), daemon=True).start()
            said_at = []; real = ns["speak_here"]
            def spy(text, more=False):
                out = real(text, more); said_at.append((time.time(), text, ns["voice_box"]["model"])); return out
            ns["speak_here"] = spy
            sa = ns["DATA_DIR"] / ("t_%s0.wav" % code); ASKED.clear(); t = time.time()
            pieces.put((sa, CALL["id"], time.time(), False, ns["wav_peak"](sa)))
            good = wait(lambda: said_at, 30)
            check(code + ": the answer is said in the language's voice", good and said_at[0][2].endswith(base + ".onnx"), said_at)
            check(code + ": the model is told which language", ASKED and ns["LANGUAGES"][code][0] in ASKED[-1], ASKED)
            if good: print("   %s: last word to first sound %.1fs (without the model's own time)" % (code, said_at[0][0] - t), flush=True)
            wait(lambda: any(i.get("kind") == "reply" for i in box.chat_log), 8); ns["speak_here"] = real; done.set(); time.sleep(.5)
            check(code + ": the chat shows what was heard and the answer", any(i.get("kind") == "you" for i in box.chat_log) and any(i.get("kind") == "reply" for i in box.chat_log), box.chat_log)
            ui(box.new_chat)
        # LANG:es from the model switches, in code
        box.call_panel = type("P", (), {"destroy": lambda s: None})()
        got = []; ns["events"].put; real_put = ns["events"].put
        ns["events"].put = lambda e: got.append(e) if e[0] == "call_answer" else real_put(e)
        ns["call_answer_now"]("SWITCH", "", CALL["id"]); ns["events"].put = real_put
        check("the model's LANG:es switches and answers in Spanish", o["talk_language"] == "es" and got and got[0][1][2] == ns["LANGUAGES"]["es"][5], got)
        ns["voice_command"]("back to English"); check("back to English lets the model go", o["talk_language"] == "en" and not ns["many_box"]["proc"])
        check("English still goes to the small model", ns["bare_words"](ns["phone_words"](make("en_GB-alan-medium", "What time is it", D + "\\t_en.wav"))).startswith("what time"))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
