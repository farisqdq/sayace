import json, os, shutil, time
D = "/root/wp/drive_c/users/root/AppData/Roaming/ScreenAnswer"
p = D + "/settings.json"
s = json.load(open(p))
s.update(welcomed=False, folder="", screen=[], place="center", schedules=[], sound=False, chat_pos=[], ask=True, tv={}, tuned=10, wake=False, opacity=90)
json.dump(s, open(p, "w"))
for n in ("chats", "error.log"):
    if os.path.exists(f"{D}/{n}"):
        shutil.move(f"{D}/{n}", f"{D}/{n}.{int(time.time()*1000)}.old")
print("reset", s.get("tuned"), s.get("place"))
