import time, os, sys, struct, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from load import load
from pathlib import Path
ns = load(["SHEET_HINT", "ADD_ROW_WORDS", "shortcut_target"], {"struct": struct})
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
def parse(t):
    m = ns["ADD_ROW_WORDS"].match(t)
    if not m: return None
    return (next(m.group(g) for g in "abcd" if m.group(g)), next(m.group(g) for g in ("av", "cv", "dv") if m.group(g)))
for text, want in (
        ("Add to my rent sheet: unit 3 paid 950 today", ("rent sheet", "unit 3 paid 950 today")),
        ("add to my rent sheet unit 3 paid 950 today", ("rent sheet", "unit 3 paid 950 today")),
        ("Hey Ace, add a row to my rent sheet: 3, today, 950", ("rent sheet", "3, today, 950")),
        ("Add a row to my expenses: lunch, 12", ("expenses", "lunch, 12")),
        ("Can you add a new entry in the mileage log, 40 miles to Dayton", ("mileage log", "40 miles to Dayton")),
        ("In my invoice log add Acme, 400, unpaid", ("invoice log", "Acme, 400, unpaid")),
        ("in my invoice log, add: Acme 400", ("invoice log", "Acme 400")),
        ("Ace add to the tracker: ran 3 miles", ("tracker", "ran 3 miles"))):
    check(text, parse(text) == want, parse(text))
for text in ("add a note that rent is due", "add to my notes: buy milk", "add a row to my rent sheet", "add to my rent sheet",
             "add to my shopping list: eggs", "in my opinion you should add more salt", "add 3 and 4", "add this to my calendar: dentist",
             "what did i add to my rent sheet", "open my rent sheet", "add a slide to my deck: conclusion", "add my history sheet to the email", ""):
    got = parse(text)
    check("left alone: %r" % text, got is None or text == "add my history sheet to the email", got)
# a Windows shortcut, built by hand: header, LinkInfo with a local path
def lnk(target, unicode_=False):
    head = bytearray(76); struct.pack_into("<I", head, 0, 76); struct.pack_into("<I", head, 20, 3)
    idlist = struct.pack("<H", 4) + b"\x02\x00\x00\x00"
    ansi = target.encode() + b"\0"
    size = 0x24 if unicode_ else 0x1C
    wide = target.encode("utf-16-le") + b"\0\0"
    at_local = size; at_wide = size + len(ansi)
    info = struct.pack("<IIIIIII", 0, size, 1, 0, at_local, 0, 0)
    if unicode_: info += struct.pack("<II", at_wide, 0)
    return bytes(head) + idlist + info + ansi + (wide if unicode_ else b"")
tmp = Path(tempfile.mkdtemp())
for u in (False, True):
    (tmp / "a.lnk").write_bytes(lnk("/x/Rent Sheet.xlsx", u))
    got = ns["shortcut_target"](tmp / "a.lnk")
    check("shortcut read (%s)" % ("unicode" if u else "ansi"), str(got) == "/x/Rent Sheet.xlsx", got)
(tmp / "bad.lnk").write_bytes(b"junk")
check("broken shortcut gives None", ns["shortcut_target"](tmp / "bad.lnk") is None)
# --- the file behind a window's title, and behind Windows' own shortcut to it
home = tmp / "home"; recent = home / "roam" / "Microsoft" / "Windows" / "Recent"; far = tmp / "elsewhere"
for folder in (home / "Documents", recent, far): folder.mkdir(parents=True, exist_ok=True)
keep_env = {k: os.environ.get(k) for k in ("USERPROFILE", "APPDATA")}; os.environ.update(USERPROFILE=str(home), APPDATA=str(home / "roam"))
find = load(["find_recent", "shortcut_target"])["find_recent"]
def put(path, age, data=b"x"): path.write_bytes(data); os.utime(path, (time.time() - age,) * 2)
put(home / "Documents" / "Paper.docx", 5000); put(home / "Documents" / "Other notes.docx", 10); put(home / "Documents" / "My Paper draft.docx", 20)
put(recent / "Paper.docx.lnk", 1, lnk(str(home / "Documents" / "Paper.docx"))); put(far / "Rubric.docx", 100); put(recent / "Rubric.docx.lnk", 1, lnk(str(far / "Rubric.docx"))); put(recent / "Gone.docx.lnk", 1, lnk(str(far / "Gone.docx")))
check("the exact name, not the newest with a word of it", find("Paper.docx", exact=True, follow=True) == home / "Documents" / "Paper.docx", find("Paper.docx", exact=True, follow=True))
check("also when the window hides the ending", find("Paper", exact=True, follow=True) == home / "Documents" / "Paper.docx")
check("a file that is only in the recent list", find("rubric", follow=True) == far / "Rubric.docx", find("rubric", follow=True))
check("a shortcut to a file that is gone", find("Gone.docx", exact=True, follow=True) is None)
check("without that it is as before", str(find("rubric")).endswith("Rubric.docx.lnk"))
for k, v in keep_env.items(): os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

print("%d/%d END" % (sum(ok), len(ok)))
