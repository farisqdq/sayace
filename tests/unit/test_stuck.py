"""The speech program gets stuck on a clip: it is given up on soon, restarted, and asked again with some quiet in front."""
import os, sys, threading, time, json, re, collections, io, wave, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
asked, plan = [], []
class Server(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])); at = body.index(b"RIFF"); asked.append((time.time(), len(body) - at, b'name="prompt"' in body))
        wait, words = plan.pop(0) if plan else (.05, "Fine."); time.sleep(wait)
        try: self.send_response(200); self.end_headers(); self.wfile.write(words.encode())
        except OSError: pass
    def log_message(self, *a): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), Server); threading.Thread(target=server.serve_forever, daemon=True).start()
class Proc:
    killed = 0
    def kill(self): Proc.killed += 1
    def poll(self): return None
def box(): return {"proc": Proc(), "address": f"http://127.0.0.1:{server.server_port}/x", "lock": threading.Lock(), "used": 0.0, "failed": 0.0}
boxes = {"ear_box": box(), "name_box": box(), "big_box": box()}; told = []
def ready(big=False):
    one = boxes["name_box" if big == "name" else "big_box" if big else "ear_box"]
    one["proc"] = one["proc"] or Proc(); return one["address"]
ns = load(["ear_ask", "ear_stuck", "quiet_first", "said_once"], {"threading": threading, "time": time, "re": re, "collections": collections, "io": io, "wave": wave,
    "urllib": urllib, "os": os, "REPORTER": {}, "NAME_LOOK": 384, "ear_ready": ready, "report": lambda *a: told.append(a[2]), **boxes})
def clip(seconds):
    out = io.BytesIO(); w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\1\0" * int(16000 * seconds)); w.close(); return out.getvalue()
def ask(seconds=1.0, **how): asked.clear(); t = time.time(); words = ns["ear_ask"](clip(seconds), prompt="Ace", **how); return words, time.time() - t
for _ in range(5): ask()
words, took = ask(); check("an ordinary clip is asked once", words == "Fine." and len(asked) == 1)
plan[:] = [(8, "never")]; words, took = ask(); check("a stuck one is given up on after 2.5 seconds", words == "Fine." and 2.4 < took < 3.2 and len(asked) == 2, (words, took))
check("   the program is started again, and asked with a third of a second more in front, hint and all", Proc.killed == 1 and asked[1][1] - asked[0][1] == 9600 and asked[1][2], (Proc.killed, asked))
plan[:] = [(.05, "Hang hang hang hang hang hang hang hang hang hang")]; words, took = ask(); check("one that comes back repeating itself is asked again the same way", words == "Fine." and len(asked) == 2 and asked[1][1] - asked[0][1] == 9600, asked)
plan[:] = [(.05, "Hang hang hang hang hang hang hang hang hang hang")] * 2; words, took = ask(); check("   and only once", len(asked) == 2 and len(words.split()) < 4, words)
plan[:] = [(3.2, "A long one.")]; words, took = ask(6.0); check("a long one is given its time", words == "A long one." and len(asked) == 1, (words, took))
plan[:] = [(3.2, "Slow.")]; words, took = ask(1.0, big=True); check("and so is the bigger model", words == "Slow." and len(asked) == 1, (words, took))
boxes["ear_box"]["took"].clear(); plan[:] = [(3.0, "First.")]; words, took = ask(); check("a PC that has not been timed yet is not hurried", words == "First." and len(asked) == 1, (words, took))
boxes["ear_box"]["took"].extend([2.0] * 9); plan[:] = [(4.0, "Slow PC.")]; words, took = ask(); check("nor is a slow one", words == "Slow PC." and len(asked) == 1, (words, took))
boxes["ear_box"]["took"].clear(); boxes["ear_box"]["took"].extend([.1] * 9); plan[:] = [(3.0, "The long one."), (.05, "The short one.")]; got = []; Proc.killed = 0
one = threading.Thread(target=lambda: got.append(ns["ear_ask"](clip(8.0)))); one.start(); time.sleep(.2); boxes["ear_box"]["lock"]; got.append(ns["ear_ask"](clip(1.0))); one.join()
check("one that waits behind another does not end it", Proc.killed == 0 and sorted(got) == ["The long one.", "The short one."], got)
check("nothing is left counted as being asked", boxes["ear_box"]["asking"] == 0, boxes["ear_box"]["asking"])
check("reports say so without the words", all("Hang" not in t for t in told) and len(told) == 4, told)
print("all good" if all(ok) else "%d FAILED" % (len(ok) - sum(ok)), len(ok))
