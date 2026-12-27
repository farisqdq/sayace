"""What a job always asks about before it does it (paying, programs, deleting for good), and what it does not stop for."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ns = load(["_SENDS", "_PAYS", "HAND_IN_WORDS", "MONEY_WORDS", "ALWAYS_ASK_WORDS", "_NOT_PAYS", "_PAYS_MORE", "_BUYING", "GONE_WORDS", "money_plain", "spends", "SHELL_WORDS",
           "RUNNABLE", "NOT_WRITTEN", "runs", "signin_named", "signin_doubt", "signin_value"], {"load_signins": lambda: signins, "save_signins": lambda *a: None, "private_host": lambda a: a.split("/")[2] if "//" in a else a})
signins = {}
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
for label, note in (("Place your order", ""), ("Buy now", ""), ("Pay $12.00", ""), ("Subscribe", ""), ("Checkout", ""), ("Proceed to checkout", ""), ("Start free trial", ""), ("Upgrade now", ""),
                    ("Upgrade to Pro", ""), ("Renew", ""), ("Book now", ""), ("Bid now", ""), ("Place bid", ""), ("Pre-order", ""), ("Top up", ""), ("Donate", ""), ("Add funds", ""), ("Rent now", ""),
                    ("Continue", "I'm placing the order"), ("Confirm", "I'm paying for the shoes"), ("", "I'm buying the tickets"), ("OK", "I'm completing the purchase"), ("Send", "I'm sending $20 to Sam"),
                    ("Next", "I'm checking out"), ("Submit order", ""), ("Complete order", ""), ("Payment", ""), ("Transfer", ""), ("Yes", "I'm transferring money to savings"), ("Confirm", "Transferring \u00a3200 to Sam"), ("Confirm", "Ordering your pizza"), ("Confirm", "I'm ordering 2 tickets"), ("Send", "Sending \u20ac50 to Sam"),
                    ("Next", "I'm checking out the basket")):
    check(f"costs money: {label!r} {note!r}", ns["spends"](label, note))
for label, note in (("Sort order", ""), ("My orders", ""), ("Order history", ""), ("Next", "I'm checking out the settings"), ("Name", "I'm putting the files in order"), ("Notebook", ""), ("Transfer files", ""),
                    ("Alphabetical order", ""), ("OK", "I'm paying attention to the title"), ("Book club", ""), ("Bookmarks", ""), ("Upgrade guide", ""), ("Track your order", ""), ("Send", "I'm sending the email to Sam"),
                    ("Reply", "I'm answering the order question"), ("Save", "I'm saving the page"), ("Reorder list", ""),
                    ("Next", "Going to the next page to check out the reviews"), ("Photos", "Checking out the photos"), ("Move", "I'm transferring 3 files")):
    check(f"costs nothing: {label!r} {note!r}", not ns["spends"](label, note))
check("subscribing on YouTube costs nothing", not ns["spends"]("Subscribe", "", "A video | https://www.youtube.com/watch?v=1"))
check("on another page it does", ns["spends"]("Subscribe", "", "News | https://news.example/a?u=https://www.youtube.com/"))
for text in ("I'm deleting it permanently", "Empty Recycle Bin", "Delete forever", "Permanently delete", "Delete account", "Format drive", "Reset this PC", "Deleting the photos for good", "Empty trash"):
    check(f"gone for good: {text!r}", ns["GONE_WORDS"].search(text))
for text in ("Delete", "Delete the draft", "Format cells", "Close tab", "Reset zoom", "Clear formatting", "Bin"):
    check(f"can be got back: {text!r}", not ns["GONE_WORDS"].search(text))
for name in ("setup.exe", "a.lnk", "b.HTA", '"C:\\x y\\go.bat"', "notes.txt.vbs", "tool.msi ", "x.exe.", "site.url"):
    check(f"a program: {name}", ns["runs"](name))
for name in ("essay.docx", "photo.jpg", "exe.txt", "notes", "sheet.xlsx"):
    check(f"not a program: {name}", not ns["runs"](name))
check("a script somebody asked for may be written", ".py" not in ns["NOT_WRITTEN"] and ".bat" in ns["NOT_WRITTEN"])
for text in ("cmd /c dir", "powershell -c x", "curl http://x", " mshta x"):
    check(f"a command: {text!r}", ns["SHELL_WORDS"].match(text))
for text in ("Downloads", "C:\\Users", "regular notes", "cmdr", "bashful"):
    check(f"no command: {text!r}", not ns["SHELL_WORDS"].match(text))
signins.update({"email": {"username": "u", "password": "p", "host": "google.com"}, "canvas": {"username": "u", "password": "p", "host": ""}})
page, doubt = ns["signin_doubt"]("email password", None, "Mail | https://evil.example/login"); check("a sign-in called email is held against its site like any other", "evil.example" in page and ns["signin_value"]("email password", page)[0] is None, (page, doubt))
page, doubt = ns["signin_doubt"]("canvas password", None, "Canvas | https://evil.example/login"); check("a site that does not sound like it is asked about", doubt == "evil.example", (page, doubt))
page, doubt = ns["signin_doubt"]("canvas password", None, "Canvas | https://school.canvas.com/login"); check("its own site is not", not doubt, (page, doubt))
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
