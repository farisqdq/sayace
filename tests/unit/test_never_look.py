"""Plain-python tests of the never-look matching: functions pulled out of screen_answer.pyw with ast."""
AT = "\x40"  # (made-up addresses with a sign-in in them, written so that nothing here looks like an email address)
import ast, math, os, re, sys, urllib.parse
SRC = os.environ.get("APP", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw"))
tree = ast.parse(open(SRC, encoding="utf-8").read())
WANT = {"private_host", "private_site", "private_label", "private_in_title", "private_titled", "private_verdict", "private_plain",
        "private_off_matches", "private_address", "never_command", "private_add", "private_add_banks", "private_remove",
        "private_asked", "private_here", "private_says"}
NAMES = {"PRIVATE_MOST", "PRIVATE_BANKS", "PRIVATE_ASKS", "PRIVATE_ADD", "PRIVATE_OFF", "PRIVATE_LIST", "PRIVATE_ADDRESSES"}
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in WANT
        or isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in NAMES]
FRONT = {"name": "Chase"}
def installed(wanted):
    return {"keepass": "KeePass", "signal": "Signal", "news": "News"}.get(wanted.lower().replace("app", "").strip(), "")
ns = {"re": re, "math": math, "urllib": urllib, "options": {"never_look": []}, "save_settings": lambda: None,
      "private_known_app": installed, "private_in_front": lambda w: "FRONT:%s" % w, "log_error": print,
      "private_of": lambda w: FRONT["name"], "private_user_window": lambda: 1, "private_broke": lambda: None}
exec(compile(ast.Module(keep, []), SRC, "exec"), ns)
ok = []
def check(name, good, extra=""):
    ok.append(bool(good))
    if not good:
        print("FAIL", name, extra)

# 1. addresses against the entry chase.com
def private(address, entries=("chase.com",)):
    ns["options"]["never_look"] = list(entries)
    return bool(ns["private_address"](address))
YES = ["chase.com", "Chase.com", "CHASE.COM/login", "www.chase.com", "secure.chase.com/web/auth", "https://chase.com",
       "http://www.chase.com:80/x", "https://chase.com:443", "chase.com:443/path", "chase.com.", "https://chase.com./a",
       "https://user:pass" + AT + "chase.com/", "user:pass" + AT + "chase.com", "https://evil.com" + AT + "chase.com/", "a.b.c.chase.com?x=1",
       "chase.com#frag", "HTTPS://Secure.Chase.COM:8443/A", "view-source:https://chase.com", "https://ch%61se.com/",
       "https://chase\u3002com/", "blob:https://chase.com/abc", "https:\\\\chase.com\\x", "https://\uff23hase.com"]
NO = ["notchase.com", "chase.com.evil.net", "https://evil.net/chase.com", "https://evil.net/?u=https://chase.com",
      "https://evil.net/#chase.com", "evil.net/login?next=chase.com", "https://chase.com" + AT + "evil.net/", "chase.co", "chase.community",
      "https://google.com/search?q=chase.com", "https://xn--chse-1oa.com", "ch\u0430se.com", "chase com login", "chase",
      "about:blank", "chrome://settings", "file:///C:/chase.com", "data:text/html,chase.com", "john" + AT + "chase.com",
      "https://evil.com\\" + AT + "chase.com", "chase-com.net", "", "https://chase.com-secure.ru"]
for a in YES:
    check("private " + repr(a), private(a))
for a in NO:
    check("not private " + repr(a), not private(a))
check("punycode entry and unicode address", private("https://b\u00fccher.de/x", ["xn--bcher-kva.de"]))
check("unicode entry and punycode address", private("xn--bcher-kva.de", ["b\u00fccher.de"]))
check("co.uk", private("https://www.barclays.co.uk/x", ["barclays.co.uk"]) and not private("notbarclays.co.uk", ["barclays.co.uk"]))
print("addresses: %d private, %d not" % (len(YES), len(NO)))

# 2. windows
V = ns["private_verdict"]
E = ["chase.com", "KeePass", "keepass.exe", "Signal", "passwords.google.com", "bankofamerica.com"]
check("program", V(["KeePass"], "keepass.exe", "db - x", None) == "KeePass")
check("program with .exe entry", V(["keepass.exe"], "keepass.exe", "", None) == "keepass")
check("title", V(["Signal"], "other.exe", "Signal", None) == "Signal")
check("title word only", not V(["Signal"], "other.exe", "Signals and systems", None))
check("keepassxc is not keepass", not V(["KeePass"], "keepassxc.exe", "KeePassXC", None))
check("browser address", V(E, "chrome.exe", "Log in - Google Chrome", "secure.chase.com/x") == "Chase")
check("browser address wins over title", not V(E, "chrome.exe", "chase.com - Google Search - Google Chrome", "google.com/search?q=chase.com"))
check("unreadable: title", V(E, "chrome.exe", "Chase Online - Google Chrome", "") == "Chase")
check("unreadable: spaced name", V(E, "firefox.exe", "Bank of America - Sign In \u2014 Mozilla Firefox", "") == "Bankofamerica")
check("unreadable: not a look-alike", not V(E, "msedge.exe", "How to purchase chairs - Microsoft Edge", ""))
check("unreadable: passwords.google.com needs both", not V(E, "chrome.exe", "Google Docs - Google Chrome", "")
      and V(E, "chrome.exe", "Google Password Manager - Google Chrome", ""))
check("google entry not every Chrome", not V(["google.com"], "chrome.exe", "Weather - Google Chrome", ""))
check("typing in the address bar", V(E, "chrome.exe", "Chase Online - Google Chrome", "goog", True) == "Chase"
      and V(E, "chrome.exe", "Chase Online - Google Chrome", "example.org", True) == "Chase")
check("site entry, plain app window", not V(E, "notepad.exe", "Chase the dog.txt", None))
check("site entry, app title holding the site", V(E, "notepad.exe", "chase.com notes", None) == "Chase")
check("empty list", not V([], "chrome.exe", "Chase", "chase.com"))

# 3. phrases
C = ns["never_command"]
def fresh(*entries):
    ns["options"]["never_look"] = list(entries)
for said, entry in [("never look at chase.com", "chase.com"), ("Never look at Chase.com.", "chase.com"),
                    ("never look at chase dot com", "chase.com"), ("never look at https://www.chase.com/login", "chase.com"),
                    ("never look at my KeePass", "KeePass"), ("Never look at Signal", "Signal"),
                    ("don't ever look at Signal", "Signal"), ("do not ever look at signal", "Signal"),
                    ("hey ace, please never look at my bank of america.com", None), ("never ever look at keepass", "KeePass"),
                    ("Ace, never look at wellsfargo.com please", "wellsfargo.com"), ("never look at the site chase.com", "chase.com")]:
    fresh()
    reply = C(said)
    check("add %r" % said, ns["options"]["never_look"] == ([entry] if entry else []), (reply, ns["options"]["never_look"]))
for said, want in [("never look at this app", "FRONT:app"), ("never look at this site", "FRONT:site"),
                   ("never look at this", "FRONT:"), ("never look at this window", "FRONT:")]:
    check("this %r" % said, C(said) == want, C(said))
fresh("chase.com", "Signal")
check("list", "chase.com, Signal" in C("what do you never look at"))
check("list, other words", C("What don't you look at?") and C("show me your never look list"))
check("take off", "Signal again" in C("you can look at Signal again") and ns["options"]["never_look"] == ["chase.com"])
check("take off by the short name", C("you can look at chase again") and ns["options"]["never_look"] == [])
NEAR = ["never look at the answers first", "I never look at my phone", "never look at the sun", "never look back",
        "never look at my grades again until friday", "don't ever look at your ex again", "never look at the price tag first",
        "what do you never look at in a resume", "you can look at it again", "you can look at my essay again",
        "look at chase.com", "never go to chase.com", "never look at this again until monday", "never look at this as a failure",
        "you can never look at that", "never look at other peoples tests", "never look a gift horse in the mouth",
        "never look at my screen", "never look at main.py", "never look at the answers", "you should never look at the sun",
        "why should you never look at an eclipse", "can i look at chase.com again", "look at signal again",
        "never look at chase.com and write me a poem about banks", "what never to look at"]
for said in NEAR:
    fresh("chase.com", "Signal")
    reply = C(said)
    check("near miss %r" % said, reply is None and ns["options"]["never_look"] == ["chase.com", "Signal"], (reply, ns["options"]["never_look"]))
print("near misses: %d" % len(NEAR))

# 4. the list itself
fresh()
ns["private_add_banks"]()
banks = ns["options"]["never_look"]
check("banks", 30 <= len(banks) <= 60 and "chase.com" in banks and "KeePass" in banks, len(banks))
check("banks twice", ns["private_add_banks"]().startswith("They are all"))
check("every bank site is a site", all(ns["private_site"](b) == b for b in banks if "." in b), [b for b in banks if "." in b and ns["private_site"](b) != b])
fresh(*["a%d.com" % i for i in range(60)])
check("full at 60", "full" in ns["private_add"]("chase.com") and len(ns["options"]["never_look"]) == 60)
fresh()
check("empty and Ace refused", "Say the name" in ns["private_add"]("  ") and "Say the name" in ns["private_add"]("Ace") and not ns["options"]["never_look"])
ns["private_add"]("x" * 500)
check("very long entry is cut", len(ns["options"]["never_look"][0]) == 80)

# 5. questions about the screen
fresh("chase.com")
for said in ["what is on my screen", "What's on my screen?", "read this", "explain this", "quiz me", "what is this", "translate this screen",
             "summarize this page", "what does this say", "log this receipt", "save proof of this", "copy the text",
             "make cards from this", "can you read this page to me", "help me with this"]:
    check("asked %r" % said, ns["private_asked"](said) == "I don't look at Chase. It's on your never look list.", ns["private_asked"](said))
for said in ["what time is it", "lock the screen", "turn off the screen", "read this file to me", "open chase", "read my notes",
             "what is the capital of france", "set a timer for 10 minutes", "turn it up", "quiet for an hour", "close this window",
             "move this window to the other screen"]:
    check("not asked %r" % said, ns["private_asked"](said) is None, ns["private_asked"](said))
FRONT["name"] = ""
check("front not private", ns["private_asked"]("what is on my screen") is None)
# 5. reviewer's findings: a trailing "again" or "anymore", and the sign-in domains
for said, want in (("never look at chase.com again", "chase.com"), ("never look at chase.com anymore", "chase.com"),
                   ("don't ever look at chase.com ever again", "chase.com"), ("never ever look at my KeePass again", "KeePass"),
                   ("never look at chase.com any more", "chase.com"), ("never look at Signal again please", "Signal")):
    fresh()
    C(said)
    check("added %r" % said, ns["options"]["never_look"] == [want], ns["options"]["never_look"])
for said in ("never look at this site again", "don't ever look at this app again", "never look at this anymore"):
    fresh()
    check("this %r" % said, str(C(said)).startswith("FRONT:"), C(said))
for said in ("never look at the answers again", "never look at my phone anymore", "never look at the sun ever again",
             "i never look at chase.com anymore", "never look at it again"):
    fresh()
    check("again near miss %r" % said, C(said) is None and not ns["options"]["never_look"], ns["options"]["never_look"])
fresh()
ns["private_add_banks"]()
for url in ("https://secure.royalbank.com/statics/login-service-ui/index", "https://www1.royalbank.com/cgi-bin/x",
            "https://connexion-mabanque.bnpparibas/login", "mabanque.bnpparibas/fr/connexion", "mijn.ing.nl", "www.ing.de/login",
            "my.1password.eu", "vault.bitwarden.eu", "lastpass.eu"):
    check("banks cover %s" % url, ns["private_address"](url) != "")
print("%d/%d END" % (sum(ok), len(ok)))
