# A phone as the page does it: knocks, meets the PC on the relay, gives the PIN. Run on Linux.
import asyncio, hashlib, hmac, json, os, sys, time, urllib.request
from pathlib import Path
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from websockets.asyncio.client import connect
D, PORT = Path(sys.argv[1]), sys.argv[2]
def derive(main, info, size, salt=None): return HKDF(hashes.SHA256(), size, salt, info).derive(main)
def log(*w): open(D / "phone.log", "a").write("%.2f %s\n" % (time.time(), " ".join(map(str, w))))
async def visit(main):
    room, hello = derive(main, b"ace room", 16).hex(), derive(main, b"ace hello", 32)
    tag = lambda who, n: hmac.new(hello, who + n, hashlib.sha256).digest()[:16]
    knock = lambda: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/ws?knock={room}").read()
    inside = False
    while True:
        knock(); born = time.time()
        async with connect(f"ws://127.0.0.1:{PORT}/api/ws?room={room}&as=phone", proxy=None) as ws:
            mine = out = inn = None; sent = 0
            while True:
                try: data = await asyncio.wait_for(ws.recv(), 3)
                except asyncio.TimeoutError:
                    if not inside: knock()
                    if not inside and time.time() - born > 17 or not inside and mine and time.time() - met > 6: break
                    continue
                except Exception:
                    break
                if isinstance(data, str):
                    out = inn = None   # (as the page does: each time the two meet, they start afresh)
                    if json.loads(data).get("peer"):
                        mine, met = os.urandom(16), time.time(); await ws.send(b"\x01" + mine + tag(b"phone", mine))
                elif data[:1] == b"\x01" and len(data) == 33:
                    salt = mine + data[1:17]
                    out, inn = AESGCM(derive(main, b"phone to pc", 32, salt)), AESGCM(derive(main, b"pc to phone", 32, salt))
                    sent += 1; count = sent.to_bytes(8, "big")
                    await ws.send(b"\x02" + count + out.encrypt(bytes(4) + count, b"J" + json.dumps({"t": "pin", "pin": "1234"}).encode(), b"\x02"))
                elif data[:1] == b"\x02" and inn:
                    try: plain = inn.decrypt(bytes(4) + data[1:9], data[9:], b"\x02")
                    except InvalidTag: continue   # still under the keys of the greeting before
                    if plain[:1] == b"J":
                        note = json.loads(plain[1:])
                        if note["t"] == "in": inside = True; log("in")
                        if note["t"] == "bye": log("bye", note.get("text")); return "bye"
                        if note["t"] in ("say", "wrong", "gone"): log(note["t"], note.get("text", ""))
async def main():
    for go in ("go1", "go2"):
        while not (D / go).exists(): await asyncio.sleep(.3)
        log("page opened")
        main_key = bytes.fromhex((D / "key.txt").read_text())
        if await visit(main_key) == "bye":
            room, born = derive(main_key, b"ace room", 16).hex(), time.time()
            while not (D / "rest").exists() and time.time() - born < 120:   # the page stops after two minutes
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/ws?knock={room}").read()
                log("knocking at the PIN screen")
                await asyncio.sleep(3)
asyncio.run(asyncio.wait_for(main(), 400))
