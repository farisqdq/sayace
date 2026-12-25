import os, sys, time, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from load import load
from pathlib import Path
ns = load(["PROOF_FOLDER", "PROOF_KEEP", "PROOF_NAME", "SAVE_PROOF_WORDS", "PROOF_ASK_WORDS", "proof_name", "proof_match", "trim_proofs"])
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
name, match = ns["proof_name"], ns["proof_match"]
t = time.mktime((2026, 12, 22, 15, 45, 7, 0, 0, -1))
n = name("History Essay: Rome <final>?/2 | Canvas", "turn in my history essay", t)
check("name is safe and dated", n.endswith("2026-12-22 15.45.07.png") and not set('<>:"/\\|?*') & set(n), n)
check("no title, no job", name("", "", t) == "Screen 2026-12-22 15.45.07.png", name("", "", t))
check("job only", name("", "submit lab 3", t).startswith("submit lab 3 2026"))
long = name("x" * 500, "y" * 500, t); check("long names are cut", len(long) < 170, len(long))
check("dots and spaces trimmed", name("Essay...  ", "", t).startswith("Essay 2026"), name("Essay...  ", "", t))
files = [name("History Essay - Canvas", "turn in my history essay", t), name("History Essay - Canvas", "turn in my history essay", t + 3600),
         name("Math homework 2", "submit math", t + 7200), name("Biology Lab Reports", "", t), "holiday.png", "notes.txt"]
got = match(files, "my history essay"); check("newest matching one", got and got[0] == files[1], got)
check("another subject", match(files, "math homework")[0] == files[2])
check("plural and singular", match(files, "biology lab report")[0] == files[3] and match(files, "lab reports")[0] == files[3])
check("a number must be that number, not part of the date", match(files, "math homework 2")[0] == files[2] and match(files, "math homework 20") is None and match(files, "history essay 12") is None)
check("no match", match(files, "chemistry quiz") is None)
check("half a match is none", match(files, "history homework") is None)
check("only little words is none", match(files, "it yet") is None and match(files, "") is None)
check("other people's files are not proof", match(files, "holiday") is None)
check("the date does not count as words", match(files, "2026") is None)
d = Path(tempfile.mkdtemp())
for i in range(305):
    (d / name("page %d" % i, "", t + i)).write_bytes(b"p")
(d / "mine.png").write_bytes(b"keep"); os.utime(d / "mine.png", (1, 1))
ns["trim_proofs"](d)
left = sorted(p.name for p in d.glob("*.png"))
check("300 kept, oldest removed, the user's own file left", len(left) == 301 and "mine.png" in left and not any(x.startswith("page 4 ") for x in left) and any(x.startswith("page 5 ") for x in left), len(left))
A, S = ns["PROOF_ASK_WORDS"], ns["SAVE_PROOF_WORDS"]
def what(x):
    m = A.fullmatch(x); return m and (m["a"] or m["b"] or m["c"])
for x, w in (("did i turn in my history essay", "my history essay"), ("did i hand in the lab", "the lab"), ("did i submit the math quiz", "the math quiz"),
             ("have i submitted my essay", "my essay"), ("did i turn my history essay in", "my history essay"), ("show my proof for history", "history"),
             ("show me my proof of the lab report", "the lab report"), ("did i turn in my essay yet", "my essay yet")):
    check(x, what(x) == w, what(x))
for x in ("save proof of this", "save proof", "keep proof of this", "take a screenshot as proof"):
    check(x, S.fullmatch(x))
for x in ("did i turn off the stove", "turn in my history essay", "submit my essay", "how do i submit my essay", "did i lock the door",
          "proof read this", "save this", "prove that", "did i turn the tv on", "what did i turn in"):
    check("left alone: " + x, not (A.fullmatch(x) or S.fullmatch(x)))
print("%d/%d END" % (sum(ok), len(ok)))
