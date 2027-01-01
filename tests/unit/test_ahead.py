"""The answer asked for at a pause (Ahead), when a pause is looked at (EarlyLook.pause), and the locked PC."""
import os, sys, threading, time, json, re, collections
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)

class Talk:
    asked = []
    def ask(self, message, model, wait, piece):
        Talk.asked.append(json.loads(message)["message"]["content"][0]["text"])
        for text in ("One, ", "two."):
            time.sleep(.1)
            if threading.current_thread().unwanted() if hasattr(threading.current_thread(), "unwanted") else False:
                return {"result": "", "is_error": True, "halted": True}
            piece(text)
        return {"result": "One, two."}
foreign = [False]
class Think(Talk):
    """The careful one, for "are you sure"."""
    asked = []
    def ask(self, *a): Think.asked.append(a); return {"result": "No, it was 18."}
ns = load(["Ahead", "talk_model", "talk_ask", "EarlyLook", "own_name", "own_heard", "own_find", "name_words", "locked_out"],
          {"wake": {}, "threading": threading, "time": time, "json": json, "re": re, "collections": collections, "log_error": lambda *a: None,
           "claude_talk": Talk(), "CALL": {"on": True, "muted": False}, "EAR": {"barge": False, "keyed": False}, "speech_ready": lambda: True,
           "options": {"ears": "auto", "calls": True, "locked_voice": False, "talk_model": "haiku"}, "pc_locked": lambda: True, "talk_foreign": lambda: foreign[0],
           "talk_question": lambda words, context, room=False: ("opus" if words.startswith("ask opus") else "haiku", words), "claude_once": Talk(), "claude_think": Think(), "THINK_ASK": "(think harder)"})
Ahead, ask = ns["Ahead"], ns["talk_ask"]
def begin(words):
    threading.Thread(target=Ahead.begin, args=(words, ""), daemon=True).start(); time.sleep(.13)
def follow(words):
    got = []; t = time.time(); report = ask("opus" if words.startswith("ask opus") else "haiku", words, lambda text: got.append((text, time.time() - t))); return report, got
begin("same"); report, got = follow("same")
check("the answer asked for ahead is used, from its first words", Talk.asked == ["same"] and "".join(g[0] for g in got) == "One, two." and got[0][1] < .05, (Talk.asked, got))
check("and only once", Ahead.now is None)
Talk.asked.clear(); begin("the first half"); one = Ahead.now; report, got = follow("the first half and the second")
check("they went on: it is dropped, and the whole question is asked", one.off and Talk.asked[-1] == "the first half and the second" and "".join(g[0] for g in got) == "One, two.", Talk.asked)
Talk.asked.clear(); begin("one"); first = Ahead.now; begin("two"); check("a second pause drops the first answer", first.off and not Ahead.now.off); follow("two"); check("   and the second is used", Talk.asked == ["one", "two"], Talk.asked)
Talk.asked.clear(); report, got = follow("nothing ahead"); check("without one it asks as always", Talk.asked == ["nothing ahead"] and report["result"] == "One, two.")
real = Talk.ask; Talk.ask = lambda self, *a: (Talk.asked.append("x"), {"result": "", "is_error": True})[1]; begin("broken"); Talk.ask = real
report, got = follow("broken"); check("one that failed is asked again", report["result"] == "One, two.", report)
Talk.asked.clear(); begin("old"); Ahead.now.began -= 20; follow("old"); check("one from long ago is not used", Talk.asked == ["old", "old"], Talk.asked)

Talk.asked.clear(); begin("ask opus this"); check("a question for another model is not asked ahead", Ahead.now is None and not Talk.asked)
report, got = follow("ask opus this"); check("   and is asked as always", Talk.asked == ["ask opus this"] and report["result"] == "One, two.")
Talk.asked.clear(); Think.asked.clear(); follow("ask opus are you sure (think harder)"); check("are you sure goes to the careful one", len(Think.asked) == 1 and not Talk.asked, (Think.asked, Talk.asked))

class Mic:
    def since(self, start): return b"\0\0" * 100
sent = []; look = ns["EarlyLook"](sent.append)
look.offer(Mic(), 1.0, 2.0, 2.1); check("no look while they are talking", not sent)
look.offer(Mic(), 1.0, 2.0, 2.35); check("a look at the first short pause", len(sent) == 1)
look.offer(Mic(), 1.0, 2.0, 2.5); look.looking = False; look.offer(Mic(), 1.0, 2.0, 2.6); check("one look for one pause", len(sent) == 1)
look.offer(Mic(), 1.0, 3.0, 3.35); check("another at the next pause", len(sent) == 2)
look.looking = False; ns["CALL"]["muted"] = True; look.offer(Mic(), 1.0, 4.0, 4.35); check("none while muted", len(sent) == 2); ns["CALL"]["muted"] = False
for at in (4.5, 5.5, 6.5, 7.5): look.looking = False; look.offer(Mic(), 1.0, at, at + .35)
check("four at most in one recording", len(sent) == 4, len(sent))
foreign[0] = True; four = ns["EarlyLook"](sent.append); four.offer(Mic(), 1.0, 2.0, 2.35); check("none in another language (that takes seconds)", len(sent) == 4); foreign[0] = False
# the name, looked at outside a call
ns["CALL"]["on"] = False; said = ["Hey Ace."]
ns["EarlyLook"].judge.__globals__.update(DATA_DIR=__import__("pathlib").Path("."), wav_store=lambda *a: None, quick_words=lambda *a: said[0], said_once=lambda w: w, NAME_HINT="",
    wake_heard=lambda w: "" if w == "Hey Ace." else w[9:] if w.startswith("Hey Ace") else None, only_name=lambda w: w == "Hey Ace.")
def named(words, then=None):
    said[0] = words; sent.clear(); ns["CALL"]["on"] = False; one = ns["EarlyLook"](sent.append); one.offer(Mic(), 1.0, 1.4, 1.7); good = one.judge(); ns["CALL"]["on"] = True
    one.offer(Mic(), 1.0, then or 1.4, (then or 1.4) + .35); return good, one, len(sent)
good, one, looks = named("Hey Ace."); check("only the name: it is not written out a second time", good and one.words == "Hey Ace." and one.upto == one.heard_to and looks == 1, (one.words, looks))
good, one, looks = named("Hey Ace.", 2.6); check("   but it is when they went on", good and one.words == "" and looks == 2, (one.words, looks))
good, one, looks = named("Hey Ace, what time"); check("   and when there was more than the name", good and one.words == "" and looks == 2, (one.words, looks))
check("locked: it does not listen", ns["locked_out"]()); ns["options"]["locked_voice"] = True; check("unless the user allowed it", not ns["locked_out"]())
print("all good" if all(ok) else "%d FAILED" % (len(ok) - sum(ok)), len(ok))
