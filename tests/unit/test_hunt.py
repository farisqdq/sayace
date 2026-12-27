""""Find the lease with the pet rule": the words for it, and files found by what is in them, with real little files."""
import csv, html, io, os, re, subprocess, sys, tempfile, threading, time, zipfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from load import load
opened, home = [], Path(tempfile.mkdtemp())
class fake_os:
    environ = {"USERPROFILE": str(home)}
    path, walk, stat = os.path, os.walk, os.stat
    startfile = staticmethod(lambda p: opened.append(Path(p).name))
def closed(): return [home / "Documents" / "Private"]
ns = load(["FOUND_FILES", "FILES_READ", "FILES_ROOM", "HUNT_KINDS", "HUNT_READS", "HUNT_NOUN", "HUNT_INSIDE", "HUNT_ELSEWHERE", "HUNT_SMALL", "HUNT_NUMBERS", "hunt_stem", "hunt_wanted", "hunt_places", "hunt_may_read", "hunt_words_of",
           "hunt_line", "hunt_judge", "hunt_by_words", "hunt_say", "hunt_open", "hunt_newest", "hunt_pick", "HUNT_THEN", "hunt_inside", "file_words", "inside"],
          {"os": fake_os, "closed_places": closed, "BACK": {"made_at": 0.0}, "BOARD": {"run": None}, "hunt_indexed": lambda w, limit=5: world["indexed"], "subprocess": subprocess, "background_run": lambda f, *a: world.update(more=a), "xlsx_text": lambda p: "Rent sheet\nunit 3 950", "pdf_text": lambda p: 1 / 0})
world = {"indexed": [], "more": None}
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
def put(place, text, days=0):
    path = home / place; path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix in (".docx", ".pptx"):
        part, tag = ("word/document.xml", "w") if path.suffix == ".docx" else ("ppt/slides/slide1.xml", "a")
        with zipfile.ZipFile(path, "w") as pack: pack.writestr(part, "".join(f"<{tag}:p><{tag}:t>{html.escape(line)}</{tag}:t></{tag}:p>" for line in text.split("\n")))
    else: path.write_bytes(text.encode())
    os.utime(path, (time.time() - days * 86400,) * 2); return path
put("Documents/Apartment 2025.docx", "LEASE AGREEMENT\nThe tenant pays 950 a month.\nPets: one cat is allowed under this rule, and no dogs. Pet deposit is 200.\nSigned in May.", 200)
put("Documents/Car lease.docx", "Lease of a car. Mileage is 12000 a year.", 10)
put("Desktop/notes.txt", "buy milk\nthe wifi code for the cabin is on the fridge", 3)
put("Downloads/History essay.docx", "The causes of the French Revolution\nBread prices doubled in 1789.", 30)
put("Documents/School/Dogs.pptx", "Dogs are loyal", 5)
put("Documents/Private/lease secret.txt", "the pet rule in a closed place", 1)
put("Downloads/scan.pdf", "%PDF", 1)
put("Documents/rent.xlsx", "x", 1)
put("Documents/~$partment.docx", "pet rule", 0)
put("Desktop/broken.docx", "x", 0).write_bytes(b"not a zip pet rule")
inside = ns["HUNT_INSIDE"]
for words, what in (("find the lease with the pet rule", "the pet rule"), ("open the essay about the french revolution", "the french revolution"), ("find the file that says wifi code", "wifi code"), ("which document mentions bread prices", "bread prices"),
                    ("where did i write about the cabin", "the cabin"), ("what does my lease say about pets", "pets"), ("find my notes on photosynthesis", "photosynthesis"), ("show me the contract that mentions late fees", "late fees"),
                    ("find the paper i wrote about dogs", "dogs"), ("look for a document containing unit 3", "unit 3")):
    found = inside.fullmatch(words)
    check(f"asked for: {words!r}", found and (found["what"] or found["what2"] or found["what3"] or found["what4"]) == what, found and found.groupdict())
for words in ("find my essay", "open spotify", "find the chat about dogs", "open my rent sheet", "find me a video about dogs", "what does this page say", "find the email about the lease", "search for shoes", "open the file", "find the red shoes with the white sole"):
    check(f"left alone: {words!r}", not inside.fullmatch(words), words)
go = ns["hunt_inside"]
said = go("find the lease with the pet rule")
check("the right lease, with its line", said and said.startswith("Found it: Apartment 2025.docx, in Documents.") and "one cat is allowed" in said and "secret" not in said and "Car lease" not in said, said)
check("open it", go("open it") == "Opening Apartment 2025.docx." and opened == ["Apartment 2025.docx"], opened)
check("an essay by its words", "History essay.docx" in (go("open the essay about the french revolution") or "") and opened[-1] == "History essay.docx", opened)
check("a note", "wifi code for the cabin" in (go("find the file that says wifi code") or ""), go("find the file that says wifi code"))
check("a slide show", "Dogs.pptx" in (go("find the presentation about dogs") or ""), go("find the presentation about dogs"))
check("a sheet", "rent.xlsx" in (go("find the spreadsheet with unit 3") or ""), go("find the spreadsheet with unit 3"))
check("what my lease says", "one cat is allowed" in (go("what does my lease say about pets") or ""), go("what does my lease say about pets"))
check("nothing of mine", go("find my notes about unicorn taxes") == "I couldn't find a file that says that in your Documents, Desktop or Downloads.", go("find my notes about unicorn taxes"))
check("not mine: it goes on as a job", go("find the report about unicorn taxes") is None, go("find the report about unicorn taxes"))
world["indexed"] = [home / "Downloads" / "scan.pdf"]
check("a PDF Windows has read", "scan.pdf" in (go("find my pdf that mentions warranty") or ""), go("find my pdf that mentions warranty"))
world["indexed"] = [home / "Documents" / "Private" / "lease secret.txt", home / "gone.docx"]
check("not one from a closed place, nor one that is gone", "secret" not in (go("find my notes about the zebra") or ""))
ns["FOUND_FILES"]["at"] = 0
check("open it, long after: not about these", go("open it") is None and go("open the second one") is None)
check("no other place's files", ns["HUNT_ELSEWHERE"].search("dogs on google") and not ns["HUNT_ELSEWHERE"].search("dogs"))
for words in ("find my essay about dogs and email it to Sam", "find my notes about the zebra and then read them to me", "find my essay about dogs, then print it"):
    check(f"more than finding is a job: {words!r}", go(words) is None, go(words))
check("two words joined by and are still what it says", not ns["HUNT_THEN"].search("dogs and cats") and not ns["HUNT_THEN"].search("the pet rule and the rent"))
check("notes in another app are not files", go("open my notes on onenote") is None, go("open my notes on onenote"))
ns["FOUND_FILES"]["at"] = time.time(); check("just found: open it is about these", ns["hunt_newest"]()); ns["BACK"]["made_at"] = time.time() + 1
check("a slide deck made since is meant instead", not ns["hunt_newest"]()); ns["BACK"]["made_at"] = 0.0
import types
cloud = types.SimpleNamespace(st_mtime=1.0, st_size=50, st_file_attributes=0x400000); ns["FILES_READ"].clear()
class Cloud(type(home)):
    def stat(s, **k): return cloud
check("a file only in the cloud is not read, and is read once it is here", ns["hunt_words_of"](Cloud(home / "Documents" / "c.txt"), cloud) == "" and not ns["FILES_READ"])
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
