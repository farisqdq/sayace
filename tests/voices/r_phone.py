"""The PC's side of r_phone.js: the real app, linked to the page, writes down what it has four times a second."""
import os, time, threading, json
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "door_watch", "wake_watch"): ns[n] = lambda *a, **k: None
ns["PORTAL_URL"] = "http://127.0.0.1:" + os.environ["PORT"]
OUT = os.environ["T_DIR"] + "\\"
def put(name, what):
    open(OUT + name + ".part", "w", encoding="utf-8").write(json.dumps(what, default=str)); os.replace(OUT + name + ".part", OUT + name)
try: ns["PORTAL_FILE"].unlink()
except OSError: pass
class Talk:
    def ask(s, message, model, timeout, on=None):
        heard = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]
        return {"result": "Answer to " + heard}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["claude_talk_ready"] = lambda *a: None; ns["chat_name"] = lambda *a: None
codes = []; real = ns.get("qr_code"); ns["qr_code"] = lambda t: (codes.append(t), real(t))[1]
HEARD = []; MODELS = []
if "fetch_checked" in ns:
    def broken(files, told): raise ConnectionResetError("connection reset")
    ns["fetch_checked"] = broken
    real_quick = ns["quick_command"]
    def quick(said):  # stands in for the other builder's "use haiku"; "use opus" is left as it is in this copy
        if said == "use opus": MODELS.append(said)
        return real_quick(said)
    ns["quick_command"] = quick
def drive():
    try:
        end = time.time() + 30
        while not ns["box_ref"] and time.time() < end: time.sleep(.1)
        time.sleep(3); box = ns["box_ref"][0]; o = ns["options"]; root = box.root
        o.update(safe=False, portal=False, countdown=0, awake=True, names=True, my_voice=False, voice_reply=False, talk_model="haiku", quiet_until=0,
                 local_model="")
        if "voice_name" in o: o.update(voice_name="alan", talk_language="en", voice_speed="fast")
        root.after(0, box.new_chat); time.sleep(.3); root.after(0, box.connect_phone)
        while not codes and time.time() < end + 20: time.sleep(.1)
        put("s_code", codes[0]); start = time.time()
        while not os.path.exists(OUT + "p_end") and time.time() - start < 80:
            time.sleep(.2)
            try:
                put("s_state", {"voice": o.get("voice_name"), "speed": o["voice_speed"], "language": o.get("talk_language"), "model": o["talk_model"],
                    "you": [str(i.get("text")) for i in box.chat_log if i["kind"] == "you"], "replies": [str(i.get("text")) for i in box.chat_log if i["kind"] == "reply"],
                    "many": bool(ns.get("many_box", {}).get("proc")), "asked_models": MODELS})
            except Exception:
                pass
    except Exception:
        import traceback; put("s_error", traceback.format_exc())
    os._exit(0)
ns["box_ref"] = []; Box = ns["AnswerBox"]; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
