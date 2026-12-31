# Gemini writes a reply because Claude could not: the line under it in the chat, on the phone and after a job, and "who answered that". The real app; Claude always fails here.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REAL = {}
from j_lib import *
import types as kinds

fresh = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), fresh)
FAIL, GEM, SAID, PHONE = {"why": "529 overloaded"}, {"text": "Paris it is.", "asked": 0}, [], []
class Down:
    ready = [1]; missed = 0; used = 0
    def ask(s, *a, **k): raise RuntimeError(FAIL["why"])
    def rest(s): pass
    def refill(s, *a): pass
class Models:
    def generate_content(s, **k): GEM["asked"] += 1; return kinds.SimpleNamespace(text=GEM["text"] if isinstance(GEM["text"], str) else GEM["text"].pop(0), usage_metadata=None)
# j_lib replaces these two; here the real ones are what is tested, with only the two AIs themselves stood in for
import types as t
def real(name): f = fresh[name]; return t.FunctionType(f.__code__, ns, name, f.__defaults__, f.__closure__)
ns["short_text"], ns["look_text"] = real("short_text"), real("look_text")
ns["claude_talk"] = ns["claude_think"] = ns["claude_once"] = ns["claude_small"] = Down(); ns["claude_step"] = Down()
ns["run_claude"] = lambda *a, **k: (1, "", FAIL["why"]); ns["claude_look"] = lambda *a, **k: (1, "", FAIL["why"])
def no_step(ask, png): raise ns["ClaudeSilent"](FAIL["why"])
ns["claude_step_look"] = no_step
ns["genai"] = kinds.SimpleNamespace(Client=lambda **k: kinds.SimpleNamespace(models=Models()))
ns["api_key"] = "made-up"; ns["provider"] = "auto"
ns["speak"] = lambda text, *a, **k: SAID.append(text); ns["phone_speak"] = lambda *a, **k: None; ns["buzz"] = lambda *a, **k: None
tell = ns["portal_tell"]; ns["portal_tell"] = lambda **k: PHONE.append(k)
LOG = ns["DATA_DIR"] / "error.log"; OLD = LOG.stat().st_size if LOG.exists() else 0  # (other tests leave theirs in it)

def drive(box):
    o = ns["options"]; o.update(wake=False, voice_reply=False, suggest=False, quiet_until=0, guest=False, local_model="", talk_model="haiku", talk_language="en", room=True, calls=True, never_look=[], job_ears=False)
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def last(): return next((i for i in reversed(box.chat_log) if i["kind"] == "reply"), {})
    def page(): return ui(lambda: box.chat_text.get("1.0", "end")) or ""
    LINE = "Gemini answered this one. Claude was too busy."
    ns["provider"] = "auto"; ns["api_key"] = "made-up"; ns["GEMINI_OUT"]["until"] = 0.0  # (the saved settings are in by now)
    ui(box.new_chat); ui(lambda: box.open_chat(wanted=True))

    ui(lambda: box.chat_send("what is the capital of France") if hasattr(box, "chat_send") else None)
    if not wait(lambda: last().get("text") == "Paris it is.", 3):
        ns["call_answer"]("what is the capital of France", "", "chat"); wait(lambda: last().get("text") == "Paris it is.")
    check("a typed question: Gemini's answer", last().get("text") == "Paris it is.", last()); check("  with the line that says why", last().get("by") == LINE, last())
    check("  it is on show, under the answer", "Paris it is.\n" + LINE in page(), page()[-200:]); check("  and on the phone as a small line", {"t": "note", "text": LINE} in PHONE, PHONE[-3:])
    if os.environ.get("SHOT"): time.sleep(.6); __import__("PIL.ImageGrab").ImageGrab.grab().save(os.environ["SHOT"])
    saved = json.loads((ns["CHATS_DIR"] / f"{box.chat_id}.json").read_text(encoding="utf-8")); check("  and kept with the chat", saved["log"][-1].get("by") == LINE, saved["log"][-1])

    had = GEM["asked"]; told = ns["quick_command"]("Who answered that?"); check("who answered that", told == "Gemini did. Claude was too busy.", told); check("  asks no AI", GEM["asked"] == had)
    told = ns["quick_command"]("Why did Gemini answer?"); check("why did Gemini answer", told == "Gemini did. Claude was too busy.", told)

    CALL = ns["CALL"]; CALL["id"] += 1; CALL["on"] = True; FAIL["why"] = "no reply within 90 seconds"; GEM["text"] = "It is Rome."
    ns["call_answer"]("and of Italy", "", CALL["id"]); wait(lambda: last().get("text") == "It is Rome.")
    check("in a call", last().get("by") == "Gemini answered this one. Claude took too long.", last()); CALL["on"] = False
    PHONE.clear(); GEM["text"] = "Madrid."; ns["call_answer"]("and of Spain", "", "phone"); wait(lambda: last().get("text") == "Madrid.")
    check("from the phone", last().get("by", "").endswith("Claude took too long.") and [k["t"] for k in PHONE if k["t"] in ("say", "note")][-2:] == ["say", "note"], (last(), PHONE[-3:]))

    ns["claude_talk"].ask = lambda *a, **k: {"result": "Lisbon."}; ns["call_answer"]("and of Portugal", "", "chat"); wait(lambda: last().get("text") == "Lisbon.")
    check("Claude is back: no line", last().get("text") == "Lisbon." and "by" not in last(), last()); told = ns["quick_command"]("who answered that"); check("  and it says who", told == "Claude Haiku did.", told)
    told = ns["quick_command"]("why did gemini answer that"); check("  and when Gemini last did", str(told).startswith("The last one was Claude Haiku. Gemini stepped in at ") and told.endswith("Claude took too long."), told)

    ns["claude_talk"].ask = Down().ask; FAIL["why"] = "529 overloaded"; GEM["text"] = "Okay."; CALL["on"] = True; box.dropped.append(("chat", "and of Peru")) if isinstance(box.dropped, list) else box.dropped.add(("chat", "and of Peru"))
    ns["call_answer"]("and of Peru", "", "chat"); wait(lambda: not box.dropped); CALL["on"] = False; ui(lambda: box.chat_say("Okay.")); check("an answer that was dropped leaves nothing behind", "by" not in last(), last())
    told = ns["quick_command"]("what model is this"); check("what model is this: the one that is picked", str(told).startswith("Haiku is answering"), told)

    # a job: Claude never gives a step, Gemini does them
    FAIL["why"] = "529 overloaded"; GEM["text"] = ['{"action":"wait","note":"having a look"}', '{"action":"done","note":"All set, the list is ready."}']
    PHONE.clear(); ui(lambda: box.start_task("make a list of three fruits")); wait(lambda: last().get("text", "").startswith("All set"), 40)
    check("a job Gemini did", last().get("text") == "All set, the list is ready." and last().get("who") == "gemini", last()); check("  the line under it", last().get("by") == "Gemini did this one. Claude was too busy.", last())
    steps = [k.get("text") for k in PHONE if k["t"] == "step"]; check("  and it was said once while it went on", steps.count("Claude was too busy, so Gemini is taking this step") == 1, steps)
    wait(lambda: not ns["busy"].is_set() and not ns["auto_running"])
    turn = {"n": 0}
    def mixed(ask, png):
        turn["n"] += 1
        if turn["n"] == 2: raise ns["ClaudeSilent"]("timed out: no reply within three minutes")
        return '{"action":"wait","note":"n"}' if turn["n"] < 4 else '{"action":"done","note":"Sorted."}'
    ns["claude_step_look"] = mixed; GEM["text"] = '{"action":"wait","note":"m"}'
    ui(lambda: box.start_task("sort my list of three fruits")); wait(lambda: last().get("text") == "Sorted.", 60)
    check("a job Claude did but for one step is Claude's", last().get("who") == "claude" and last().get("by") == "Gemini did 1 of the 4 steps. Claude took too long.", last())
    turn["n"] = 0; ns["claude_step"].missed = 9; replies = ["The page says there is no internet connection.", '{"action":"done","note":"Ready."}']
    ns["claude_step_look"] = lambda ask, png: replies.pop(0); ns["claude_look"] = lambda *a, **k: (0, "The page says there is no internet connection.", "")
    ui(lambda: box.start_task("tidy my list of three fruits")); wait(lambda: last().get("text") == "Ready.", 60)
    check("Claude replied without a step: that is the reason given", last().get("by") == "Gemini did 1 of the 2 steps. Claude's answer couldn't be used.", last())
    text = LOG.read_bytes()[OLD:].decode("utf-8", "replace") if LOG.exists() else ""
    check("nothing new went wrong", not re.search(r"NameError|AttributeError|UnboundLocalError|KeyError|TclError", text), text[-1500:])
start(drive)
