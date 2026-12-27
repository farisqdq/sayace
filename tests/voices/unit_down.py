"""Downloads of voices and the speech model from a stand-in web server on 127.0.0.1."""
import os, time, threading, hashlib, http.server, types, shutil
from load import ns
os.environ["no_proxy"] = "127.0.0.1"
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else repr(extra)[:600])
MODE = {"m": "good"}
def body(name): return (name.encode() * 40000)[:1_000_000 if name.endswith((".onnx", ".bin")) else 4000]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        data = body(self.path.rsplit("/", 1)[-1]); m = MODE["m"]
        if m == "missing": self.send_response(429); self.end_headers(); return
        if m == "slow": time.sleep(1.5)
        self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers()
        if m == "wrong": data = b"x" * len(data)
        if m == "cut": self.wfile.write(data[:len(data) // 2]); self.close_connection = True; return
        self.wfile.write(data)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/"
o = ns["options"]; ns["PIPER_HOME"] = base
for b, p in list(ns["VOICE_PACKS"].items()):
    a, j = body(b + ".onnx"), body(b + ".onnx.json")
    ns["VOICE_PACKS"][b] = (p[0], hashlib.sha256(a).hexdigest(), len(a), hashlib.sha256(j).hexdigest(), len(j))
m = body("ggml-small-q5_1.bin"); ns["MULTI_EAR"] = (base + "ggml-small-q5_1.bin", hashlib.sha256(m).hexdigest(), len(m), "ggml-small-q5_1.bin")
S = ns["SPEECH_DIR"]; shutil.rmtree(S, ignore_errors=True); S.mkdir(parents=True); (S / "ready.txt").write_text(ns["SPEECH_VERSION"])
for one in ns["pack_files"]("en_GB-alan-medium"):
    (S / one[3]).write_bytes(b"a"); (S / (one[3] + ".ok")).write_text("ok")
said, phone, spoken = [], [], []
class Box:
    def chat_say(self, t): said.append(t)
    def build_settings(self): pass
ns["events"] = types.SimpleNamespace(put=lambda e: e[1](Box()) if e[0] == "record_window" else None)
ns["speak"] = lambda t, rest=False: spoken.append(t); ns["save_settings"] = lambda: None; ns["portal_tell"] = lambda **k: phone.append(k)
ns["internet_up"] = lambda: True
def settle():
    end = time.time() + 20
    while (ns["FETCH"]["what"] or not said) and time.time() < end: time.sleep(0.05)
    time.sleep(0.1)
def left(): return [p.name for p in S.iterdir() if p.name.endswith(".part") or "amy" in p.name]

for mode, word in (("wrong", "whole"), ("cut", "whole"), ("missing", "Amy")):
    MODE["m"] = mode; said.clear()
    first = ns["voice_change"]("amy"); settle()
    check(f"{mode}: says it is getting it first", first.startswith("Getting Amy's voice, about"), first)
    check(f"{mode}: says so in plain words", said and word in said[-1] and "Nothing has changed" in said[-1] and "Error" not in said[-1], said)
    check(f"{mode}: the old voice stays, nothing half done is left", o["voice_name"] == "alan" and not left(), (o["voice_name"], left()))
real = shutil.disk_usage
ns["shutil"].disk_usage = lambda p: types.SimpleNamespace(free=1000)
MODE["m"] = "good"; said.clear(); ns["voice_change"]("amy"); settle()
check("full drive: says so, nothing changes", said and "drive is full" in said[-1] and o["voice_name"] == "alan" and not left(), said)
ns["shutil"].disk_usage = real
MODE["m"] = "slow"; said.clear(); spoken.clear()
ns["voice_change"]("amy"); time.sleep(0.2)
check("while it comes: the old voice still speaks", ns["voice_file"]().endswith("alan-medium.onnx") and o["voice_name"] == "alan")
check("a second fetch is not started", "still getting Amy" in ns["voice_change"]("joe"))
settle(); time.sleep(0.3)
check("good: switched after the check", o["voice_name"] == "amy" and ns["voice_file"]().endswith("en_US-amy-medium.onnx"), o["voice_name"])
check("says one line in the new voice", said == ["Hi, this is how I sound now."] and spoken == said, (said, spoken))
check("the phone is told what is chosen now", phone and phone[-1]["t"] == "set" and phone[-1]["set"]["voice"] == "amy")
check("already here: no download", ns["voice_change"]("alan") == "Hi, this is how I sound now." and ns["voice_change"]("amy") == "Hi, this is how I sound now.")
check("old voice", ns["voice_command"]("go back to your old voice") and o["voice_name"] == "alan")
os.remove(S / "en_US-amy-medium.onnx"); o["voice_name"] = "amy"
check("files of the picked voice gone: Alan speaks", ns["voice_file"]().endswith("alan-medium.onnx"))
o["voice_name"] = "alan"

MODE["m"] = "cut"; said.clear()
first = ns["switch_language"]("ar"); settle()
check("language: says what it is getting and how much", first.startswith("Getting Arabic, about"), first)
check("language: cut off, stays in English", o["talk_language"] == "en" and said and "Nothing has changed" in said[-1], said)
MODE["m"] = "slow"; said.clear(); spoken.clear()
ns["switch_language"]("ar"); time.sleep(0.2)
check("until it is here it stays in English", ns["talk_language"]() == "en" and not ns["talk_rule"]())
settle()
check("language: switched and said in it", o["talk_language"] == "ar" and said == [ns["LANGUAGES"]["ar"][5]] and spoken == said, said)
check("Arabic voice for Arabic, Alan for English notices", ns["voice_file"]("مرحبا").endswith("kareem-medium.onnx")
      and ns["voice_file"]("Done.").endswith("alan-medium.onnx"))
check("already here: answers at once in the language", ns["switch_language"]("ar") == ns["LANGUAGES"]["ar"][5])
check("back to English", ns["voice_command"]("back to English") == "Back to English." and o["talk_language"] == "en")
ns["OTHER_VOICES"].update(have=set(), told=set()); said.clear()
ns["switch_language"]("ja"); time.sleep(0.5)
check("no voice at all: says so once", said == ["I have no voice for Japanese, so I'll show my answers instead of saying them."], said)
ns["no_voice_check"](); check("only once", len(said) == 1)
check("and no Piper voice is used for it", ns["voice_for"]("こんにちは") is None and ns["voice_for"]() is None and ns["voice_for"]("Done.") )
check("unknown code", "can't speak" in ns["switch_language"]("xx"))
print("%d/%d END" % (sum(ok), len(ok)))
