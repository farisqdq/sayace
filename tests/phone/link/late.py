"""One of the PC's five sockets reaches the relay late. It lands on the copy where the phone is, so it takes the place of
the socket that was chosen. The phone has to get in all the same, and has to stay in.   python3 late.py [seconds late]"""
import asyncio, os, pathlib, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]
RELAY, SLOW, LATE = 8981, 8982, float(sys.argv[1]) if len(sys.argv) > 1 else 1.3
count = 0


async def pump(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data); await writer.drain()
    except OSError: pass
    finally: writer.close()


async def carry(reader, writer):
    global count
    count += 1
    if count % 5 == 0: await asyncio.sleep(LATE)
    back, on = await asyncio.open_connection("127.0.0.1", RELAY)
    await asyncio.gather(pump(reader, on), pump(back, writer), return_exceptions=True)


async def main():
    relay = subprocess.Popen(["node", str(ROOT / "portal/api/ws.js")], stdout=subprocess.DEVNULL,
                             env={**os.environ, "PORT": str(RELAY), "NODE_PATH": str(ROOT / "portal/node_modules")})
    server = await asyncio.start_server(carry, "127.0.0.1", SLOW); await asyncio.sleep(1)
    folder, key = pathlib.Path(tempfile.mkdtemp()), os.urandom(32).hex()
    (folder / "key.txt").write_text(key); (folder / "go1").write_text("")
    phone = subprocess.Popen([sys.executable, str(ROOT / "tests/door/f_phone.py"), str(folder), str(RELAY)], stderr=subprocess.DEVNULL)
    await asyncio.sleep(2); began = time.time()
    pc = subprocess.Popen([sys.executable, str(HERE / "pc.py"), key, "20"], env={**os.environ, "PORT": str(SLOW)},
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(18)
    lines = (folder / "phone.log").read_text().splitlines(); at = [float(line.split()[0]) - began for line in lines if line.endswith(" in")]
    print("in after:", " ".join(f"{a:.1f}" for a in at) or "never", " sockets dialed:", count)
    print("PASS" if at and at[0] < 6 and count <= 10 else "FAIL", f"the phone gets in with a socket {LATE:.1f} s late, and the PC does not dial again and again")
    for each in (pc, phone, relay): each.kill()
asyncio.run(main())
