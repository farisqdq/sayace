"""The PC's real PhoneLink, on its own: numbered messages both ways, and what arrived."""
import ast, base64, collections, hashlib, hmac, json, os, pathlib, queue, sys, threading, time
src = (pathlib.Path(__file__).resolve().parents[3] / "screen_answer.pyw").read_text(encoding="utf-8")
keep = [n for n in ast.parse(src).body if getattr(n, "name", "") in ("PhoneLink", "derive")]
ns = {k: v for k, v in globals().items()}
ns.update(PORTAL={"state": ""}, PORTAL_URL=os.environ.get('SITE') or f"http://127.0.0.1:{os.environ.get('PORT', '8801')}")
exec(compile(ast.Module(body=keep, type_ignores=[]), "link", "exec"), ns)
Link = ns["PhoneLink"]; Link.LIFE = float(os.environ.get("LIFE", "225"))
got, ups, seconds = [], [0], float(sys.argv[2])
def note(what):
    if what.get("t") == "pin" and not link.ready:
        rel = what.get("rel")
        if rel and link.theirs != rel.get("e"): link.theirs, link.got = rel["e"], 0
        link.first(t="in", rel={"e": link.me, "got": link.got}, pc="TEST", voice=True, quick=True, screens=1); link.admit(rel); ups[0] += 1
    elif link.ready and what.get("t") == "text": got.append(what["text"])
gone = []
link = Link(bytes.fromhex(sys.argv[1]), lambda c: None, note, lambda last, piece: got.append(int.from_bytes(piece[:4], "big")), lambda: gone.append(time.time()))
threading.Thread(target=link.run, args=(25,), daemon=True).start()
sent, end = 0, time.time() + seconds
while time.time() < end:
    time.sleep(0.05)
    if ups[0]: sent += 1; link.note(t="say", text=f"n{sent}")
time.sleep(6); link.note(t="say", text="last"); time.sleep(3)
print(json.dumps({"sent": sent, "got": got, "ups": ups[0], "gone": len(gone), "left": len(link.unacked)}))
