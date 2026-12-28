"""Test my microphone": the words that start it, and what it makes of the numbers."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from load import load
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good; print(("PASS " if good else "FAIL ") + name, extra if not good else "")
ns = load(["MIC_WORDS", "mic_numbers", "mic_advice", "HISS"], {"speech_ready": lambda: True})
for words in ("test my microphone", "test my mic", "check the mic", "microphone test", "do a mic test", "what can you hear", "test your hearing"): check(f"starts it: {words!r}", ns["MIC_WORDS"].fullmatch(words))
for words in ("can you hear me", "open the microphone setting", "test me", "mute my microphone", "check my essay"): check(f"does not: {words!r}", not ns["MIC_WORDS"].fullmatch(words))
def told(room, mine, yours, words="hello there", others=()):
    found = ns["mic_numbers"]([room] * 20, None if mine is None else [mine] * 40, [room] * 60 + [yours] * 40)
    if mine is None: found["mine"] = None
    return ns["mic_advice"](found, words, others)
lines, best = told(60, 800, 9000); check("all is well", best.startswith("It all looks good") and "loud and clear" in lines[0] and "well below yours" in lines[2], (lines, best))
lines, best = told(0, None, 0, ""); check("a dead microphone", "Nothing comes in" in best and "nothing at all" in lines[0], (lines, best))
lines, best = told(300, 200, 300, "", ["Headset (USB)"]); check("only the room, and there is another one", "didn't hear you" in best and "Headset (USB)" in best, (lines, best))
lines, best = told(60, 8000, 9000); check("the speakers are nearly as loud as they are", "Turn your speakers down" in best and "about as loud as yours" in lines[2], (lines, best))
lines, best = told(60, 12000, 9000); check("louder than they are", "louder than yours" in lines[2] and "headphones" in best, (lines, best))
lines, best = told(60, 100, 32500); check("turned up too far", "turned up too far" in best, (lines, best))
lines, best = told(40, 60, 500); check("too soft", "turn the volume up" in best, (lines, best))
lines, best = told(1000, 1200, 3500); check("a loud room", "The room is nearly as loud" in best, (lines, best))
lines, best = told(60, None, 9000); check("quiet hours: its own voice is not tested, and nothing is said of it", len(lines) == 3 and best.startswith("It all"), lines)
lines, best = told(60, 90, 9000, ""); check("loud, and no words", "made no words" in best and "no words" in lines[-1], (lines, best))
print("all good" if not bad else f"{bad} BAD"); sys.exit(bool(bad))
