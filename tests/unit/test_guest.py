"""Guest mode: which words turn it on and off, what is still done for a guest, the PIN and its waits, and that nothing of the owner's reaches the model."""
import collections, hashlib, hmac, re
from load import load
import time

ok = []
def check(name, good): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name)

store, now = {"rec": []}, {"t": 1_000_000.0}
Clock = __import__("types").SimpleNamespace(time=lambda: now["t"], strftime=time.strftime, localtime=time.localtime)
opts = {"guest": False}
ns = load(["GUEST_ON", "GUEST_OFF", "GUEST_DO", "GUEST_ONLY", "GUEST_LATER", "GUEST_REFUSED", "guest_on", "guest_may", "guest_note", "guest_pin_right", "pin_hash", "said_words", "time_words",
           "own_name", "facts_text", "recall_note_for", "guest_later", "guest_answer", "GUEST", "GUEST_FILE", "GUEST_WAITS", "GUEST_LOCK"],
          {"collections": collections, "options": opts, "hashlib": hashlib, "hmac": hmac, "PHONE_ASIDE": "\n(aside", "DATA_DIR": __import__("pathlib").Path("."), "log_error": lambda *a: None,
           "kept_load": lambda path, what: [dict(one) for one in store["rec"]], "kept_save": lambda path, items: store.update(rec=[dict(one) for one in items]),
           "load_facts": lambda: ["My dog is called Quillon"], "recall": lambda words, context: (["an earlier chat"], True)})
ns["time"] = Clock
def plain(t): return ns["said_words"](t)

for said in ("guest mode", "Ace, guest mode", "Hey Ace, turn on guest mode.", "start guest mode", "switch to guest mode", "Guest mode on", "please go into guest mode", "guess mode"):
    check(f"on: {said}", ns["GUEST_ON"].fullmatch(plain(said)))
for said in ("turn off guest mode", "end guest mode", "guest mode off", "leave guest mode", "Ace, exit guest mode", "stop guest mode", "turn guest mode off"):
    check(f"off: {said}", ns["GUEST_OFF"].fullmatch(plain(said)) and not ns["GUEST_ON"].fullmatch(plain(said)))
for said in ("what is guest mode", "does guest mode hide my chats", "write about guest mode in Windows", "I have a guest", "make the guest bed", "guest list for my party", "turn off the lights"):
    check(f"neither: {said}", not ns["GUEST_ON"].fullmatch(plain(said)) and not ns["GUEST_OFF"].fullmatch(plain(said)))
for said in ("turn the volume up", "volume down 10", "mute", "pause the music", "next song", "louder please", "set the volume to 40"):
    check(f"done for a guest: {said}", ns["guest_may"](said))
for said in ("read my notes", "lock my computer", "open Spotify", "mute my phone calls and open mail", "turn the tv off", "shut down the pc", "press enter", "play", "what did I copy",
             "turn the volume up and read my notes", "send a message to Sam", "delete the file"):
    check(f"not done for a guest: {said}", not ns["guest_may"](said))

check("before: the model is told the facts", "Quillon" in ns["facts_text"]() and ns["guest_note"]() == "")
opts["guest"] = True
check("guest: no facts", ns["facts_text"]() == "")
check("guest: nothing from earlier chats", ns["recall_note_for"]("what did we say last time", "") == "")
check("guest: the model is told who it is talking to", "guest" in ns["guest_note"]() and "Never reply with JOB" in ns["guest_note"]())

salt = "ab" * 16
store["rec"] = [{"salt": salt, "pin": ns["pin_hash"]("2468", salt), "wrong": 0}]
right = ns["guest_pin_right"]
check("the right PIN", right("2468") == "")
check("a wrong one", right("1111") == "That's not it." and store["rec"][0]["wrong"] == 1)
check("the right one starts the count again", right("2468") == "" and store["rec"][0]["wrong"] == 0)
said = [right("0000") for _ in range(5)]
check("the fifth wrong one makes it wait a minute", said[3] == "That's not it." and said[4] == "Too many wrong tries. Wait 1 minute.")
check("the right one waits as well", right("2468").startswith("Too many wrong tries"))
now["t"] += 61
check("and is taken after that", right("2468") == "")
for _ in range(5): right("0000")
now["t"] += 61
said = [right("0000") for _ in range(5)]
check("the next wait is longer", said[-1] == "Too many wrong tries. Wait 2 minutes.")
now["t"] += 10_000
for _ in range(80): right("0"); now["t"] += 4000
check("but never more than an hour", store["rec"][0]["until"] - now["t"] <= 3600)
store["rec"] = []
check("a file that can't be read does not let anybody in", right("2468") != "")
check("an empty PIN is not a PIN", right("") != "")

G = ns["GUEST"]
answer = ns["guest_answer"]
G["asked"] = ["why"]
check("the answer to a guest is shown", answer(None, "chat", "why", "Because.") == "Because." and "Because." in G["ok"] and not G["asked"])
check("the owner's late answer is kept for them", answer(None, "chat", "my grades", "An A.") is None and "An A." in store["rec"][-1]["say"][0])
G["asked"] = ["why"]; check("no answer: it says what it can do", answer(None, "chat", "why", "") == ns["GUEST_ONLY"])
G["asked"] = ["why"]; opts["guest"] = False
check("a guest's late answer is not put in the owner's chat", answer(None, "chat", "why", "Because.") is None)
check("and the owner's same question after it is answered", answer(None, "chat", "why", "Because.") == "Because.")
G["later"].clear()
for number in range(300): ns["guest_later"]("beside", number)
check("what waits has an end", len(G["later"]) == 200)
for number in range(150): ns["guest_later"]("say", (f"line {number}", None, False))
check("words that wait are on the disk, the last hundred of them", len(store["rec"]) == 100 and store["rec"][-1]["say"] == ["line 149", None, False] and len(G["later"]) == 200)
print(f"{sum(ok)}/{len(ok)}")
