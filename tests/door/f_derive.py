# Linux: the door's own room derivation and phone filter against the app's.
import ast, hashlib, hmac, json, os, time
src = open("/home/user/sayace/screen_answer.pyw").read()
tree = ast.parse(src)
ns = {"json": json, "time": time, "hashlib": hashlib, "hmac": hmac}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in ("derive", "phone_rooms"):
        exec(compile(ast.Module([node], []), "app", "exec"), ns)
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "DOOR_SOURCE":
        door = ast.literal_eval(node.value)
d = dict(ns)
for node in ast.parse(door).body:
    if isinstance(node, ast.FunctionDef) and node.name in ("room", "phones"):
        exec(compile(ast.Module([node], []), "door", "exec"), d)
d["unseal"] = lambda data: data
now, bad = time.time(), 0
for trial in range(300):
    k = lambda: os.urandom(32).hex()
    phones = [{"key": k(), "added": now - 90000 * (i % 2), "last": (i % 3) * 5.0, **({"fresh": "x"} if i % 4 < 2 else {}),
               **({"next": k()} if (i + trial) % 3 == 0 else {})} for i in range(trial % 9)]
    ns["load_phones"] = lambda: {"phones": phones}
    app = set(ns["phone_rooms"]())
    mine = {room for room, until in d["phones"](json.dumps({"phones": phones}).encode()) if now < until}
    bad += app != mine
print("PASS rooms and filter the same as the app's in 300 lists" if not bad else "FAIL %d differ" % bad)
