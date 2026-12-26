"""How the name gets written down, and what must not count as the name. (5.59: only 24 of 120 were taken before.)"""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ns = load(["WAKE_SAID", "WAKE_NEAR", "WAKE_TWICE", "wake_heard", "only_name", "after_name"], {"options": {"calls": True}})
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
for said in ("Ace", "ace.", "Hey Ace", "hey, ace!", "Yo Ace", "Okay Ace", "You Ace.", "He ace.", "Here Ace.", "Your ace", "Yoase.", "Yoast.", "Your race."):
    check(f"{said!r} is the name on its own", ns["only_name"](said) and ns["wake_heard"](said) == "", ns["wake_heard"](said))
for said, rest in (("Ace, open Spotify", "open Spotify"), ("You Ace, what's the weather like?", "what's the weather like"), ("Hey Ace. What is 7 times 8?", "What is 7 times 8")):
    check(f"{said!r} has a request in it", (ns["wake_heard"](said) or "").rstrip("?") == rest and not ns["only_name"](said), ns["wake_heard"](said))
for said in ("Hey guys", "Yes", "Hey, is that it?", "Eight of them", "Hey, say that again", "Your race starts at five", "Okay", "Your place", "You always say that",
             "Here is the thing", "Yeah no", "A sandwich", "Acer laptop", "aced it", "driveway driveway driveway", "", "It's not a lot of stuff."):
    check(f"{said!r} is not the name", ns["wake_heard"](said) is None, ns["wake_heard"](said))
for said in ("Peace.", "He is.", "Pays."):
    check(f"{said!r} said twice in a row is", bool(ns["WAKE_TWICE"].fullmatch(said) and ns["WAKE_NEAR"].fullmatch(said)))
for said in ("It's", "Yes.", "Nice.", "Please.", "Okay.", "Here."):
    check(f"{said!r} said twice in a row is not", not ns["WAKE_TWICE"].fullmatch(said))
check("the request survives a misspelled name", ns["after_name"]("Hey eights, open Spotify.") == "open Spotify", ns["after_name"]("Hey eights, open Spotify."))
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
