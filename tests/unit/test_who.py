"""When Gemini had to write a reply for Claude, a line under it says so and why; "who answered that" says it aloud. Run: python3 test_who.py"""
import ast, os, re, threading, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, "../../screen_answer.pyw"), encoding="utf-8").read()
WANT = {"STOOD", "STAND_IN", "ANSWERED", "stood", "stand_why", "stand_in", "looked_by", "answered_by", "job_by", "WHO_ANSWERED", "who_answered", "short_text", "look_text",
        "TALK_NAMES"}
W = {"claude": (1, "", "529 overloaded"), "gemini": "From Gemini.", "limit": False, "spare": True, "raise": None, "installed": "claude", "warm": False}
def ask_claude(*a, **k):
    if W["raise"]: raise W["raise"]
    return W["claude"]
def gemini(**k):
    if isinstance(W["gemini"], Exception): raise W["gemini"]
    return types.SimpleNamespace(text=W["gemini"])
import json, pathlib, tempfile
ns = dict(re=re, threading=threading, time=time, json=json, provider="auto", options={"claude_model": "sonnet", "local_model": ""}, api_key="made-up", MODEL="m", DATA_DIR=pathlib.Path(tempfile.mkdtemp()),
          limited=lambda: W["limit"], limit_line=lambda told=True: "Claude is out until 2:30 PM.", find_claude=lambda: W["installed"], claude_warm_ok=lambda: W["warm"],
          run_claude=ask_claude, claude_look=ask_claude, gemini_spare=lambda: W["spare"], add_usage=lambda *a: None, count_gemini=lambda r: None, picture_type=lambda p: "image/png",
          log_error=lambda w: None, ollama_text=lambda p: "From the model on this PC.",
          genai=types.SimpleNamespace(Client=lambda **k: types.SimpleNamespace(models=types.SimpleNamespace(generate_content=gemini))),
          types=types.SimpleNamespace(HttpOptions=lambda **k: None, GenerateContentConfig=lambda **k: None, ThinkingConfig=lambda **k: None, Part=types.SimpleNamespace(from_bytes=lambda **k: None)))
for node in ast.parse(SRC).body:
    name = getattr(node, "name", "") or (getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) else "")
    if name in WANT: exec(compile(ast.Module([node], []), "ace", "exec"), ns)
good, bad = 0, []
def check(what, ok, more=""):
    global good
    good += bool(ok)
    if not ok: bad.append(what); print("BAD", what, more)
short, look, stand, LINES, who = ns["short_text"], ns["look_text"], ns["stand_in"], ns["STAND_IN"], ns["who_answered"]
why = lambda: getattr(ns["STOOD"], "why", None)

check("nothing asked yet", "haven't answered" in who("who answered that"), who("who answered that"))
# the words and the picture: each reason in plain words
for problem, says in ((("", "529 overloaded"), "Claude was too busy"), (("Not logged in. Please run /login", ""), "Claude isn't signed in (Settings, AI)"),
                      (("", "no reply within 90 seconds"), "Claude took too long"), (("", "failed to connect"), "I couldn't reach Claude"), (("", ""), "Claude didn't answer"),
                      (("", "segfault at 0x0"), "Claude didn't answer")):
    W["claude"] = (1, *problem)
    for get in (lambda: short("q"), lambda: look("q", b"")):
        LINES.clear(); answer = get(); stand(answer, "Claude Haiku")
        check(f"{problem}", answer == "From Gemini." and LINES.get(answer) == f"Gemini answered this one. {says}.", (answer, LINES))
W["limit"] = True; short("q"); stand("Hi."); check("the plan ran out: until when", LINES["Hi."] == "Gemini answered this one. Claude is out until 2:30 PM.", LINES); W["limit"] = False
check("asked about it", who("who answered that") == "Gemini did. Claude is out until 2:30 PM.", who("who answered that"))
# Claude did it, or nobody was meant to: no line
W["claude"] = (0, "From Claude.", ""); LINES.clear()
for get in (lambda: short("q"), lambda: look("q", b"")):
    stand(get(), "Claude Haiku"); check("Claude answered: no line", not LINES and why() == "", LINES)
check("and it is said who", who("who answered that") == "Claude Haiku did.", who("who answered that"))
check("why Gemini, when the last one was Claude", re.fullmatch(r"The last one was Claude Haiku\. Gemini stepped in at \d+:\d\d [AP]M\. Claude is out until 2:30 PM\.", who("why did gemini answer that")), who("why did gemini answer that"))
W["claude"] = (1, "", "529"); W["spare"] = False; check("nobody answers: no line", look("q", b"") == "" and why() == ""); stand(""); check("  nor for an empty answer", not LINES); W["spare"] = True
W["gemini"] = RuntimeError("down"); check("Gemini fails too: no line", short("q") == "" and why() == ""); W["gemini"] = "From Gemini."
ns["options"]["local_model"] = "tiny"; stand(short("q"), "Claude Haiku"); check("the model on this PC was picked: no line, and it gets the credit", not LINES and who("who answered that") == "The model on this PC did.", (LINES, who("who answered that"))); ns["options"]["local_model"] = ""
ns["answered_by"]("Claude Haiku"); ns["provider"] = "gemini"; check("Claude's answer stays Claude's after Gemini is picked in Settings", who("was that claude") == "Claude Haiku did.", who("was that claude"))
stand(short("q"), "Gemini"); check("Gemini was picked: no line", not LINES and "Answers from is set to Gemini" in who("why gemini"), (LINES, who("why gemini"))); ns["provider"] = "auto"
W["installed"] = ""; stand(short("q"), "Gemini"); check("Claude is not on this PC: no line", not LINES and "isn't set up" in who("why gemini"), (LINES, who("why gemini"))); W["installed"] = "claude"
ns["answered_by"]("Gemini"); check("a second opinion from Gemini", "asked for it" in who("who answered that"), who("who answered that"))
# an answer that comes back word for word later, from Claude this time, does not keep the old line
W["claude"] = (1, "", "529"); short("q"); stand("Yes."); W["claude"] = (0, "Yes.", ""); short("q"); stand("Yes.", "Claude Haiku"); check("the same words from Claude later: no line", not LINES, LINES)
W["claude"] = (1, "", "529"); short("q")
other = []; t = threading.Thread(target=lambda: other.append(why())); t.start(); t.join(); check("another thread's answer has nothing to do with it", other == [None], other)
for n in range(50): stand(f"answer {n}")
check("never more than 20 are kept", len(LINES) == 20 and "answer 49" in LINES, len(LINES)); LINES.clear()
# what the answer hotkey says when Claude fails is a sentence for people already
for text, says in (("Claude isn't signed in. Open Settings, AI, and press Set up next to Sign in with Claude.", "Claude isn't signed in (Settings, AI)"),
                   ("Claude took too long, so I stopped waiting. Try again in a moment.", "Claude took too long"), ("Claude is very busy right now. Try again in a minute.", "Claude was too busy"),
                   ("I can't reach the internet. Check your Wi-Fi or cable, then try again.", "I couldn't reach Claude")):
    check(f"hotkey: {text[:25]}", ns["stand_why"](text) == says, ns["stand_why"](text))
# jobs
by = ns["job_by"]
check("a job Claude did", by("Done.", "claude", 5, []) == "claude" and not LINES and who("who answered that") == "Claude Sonnet did.", (LINES, who("who answered that")))
check("a job stopped before the first step", by("Stopped.", None, 0, []) is None and not LINES)
check("Gemini did a few steps: still Claude's", by("Sent it.", "gemini", 12, ["Claude took too long"] * 3) == "claude" and LINES["Sent it."] == "Gemini did 3 of the 12 steps. Claude took too long.", LINES)
check("Gemini did most", by("Saved.", "claude", 5, ["Claude took too long", "Claude was too busy", "Claude was too busy"]) == "gemini" and LINES["Saved."] == "Gemini did 3 of the 5 steps. Claude was too busy.", LINES)
check("Gemini did all", by("", "gemini", 1, ["Claude was too busy"]) == "gemini" and LINES["Finished."] == "Gemini did this one. Claude was too busy.", LINES)
# the words it is asked with, and the ones that mean something else
for words in ("who answered that", "who just answered me", "which ai was that", "what model answered that", "which model did that", "was that gemini", "is this claude or gemini", "why gemini", "why did gemini answer",
              "why did gemini answer that instead of claude", "why did you use gemini", "why are you using gemini instead of claude", "why is it using gemini", "how come gemini answered that", "why was that gemini",
              "why did it use gemini", "it used gemini instead of claude wtf", "you used gemini again", "which one answered that", "why did gemini do that", "why does it use gemini", "did gemini answer that", "did claude write this", "why didnt claude answer", "why not claude",
              "why did you answer with gemini", "why did gemini step in", "who answered the question", "why wasnt that claude"):
    check(f"asked: {words}", who(words), words)
for words in ("who wrote this", "who made this game", "who said that", "who did that", "who is that", "what is gemini", "why is claude down", "use gemini", "is gemini better than claude", "open gemini", "who answered the door",
              "which model are you using", "why is the sky blue", "is that a good price", "was that my mom", "what one is that", "when is gemini season", "why is gemini so slow", "is this one better", "did gemini come out in 2023", "why didnt claude monet paint more", "why not"):
    check(f"something else: {words}", who(words) is None, who(words))
m = SRC[SRC.index("def model_command("):]; check("what model is this still names the one that is picked", 0 < m.index("is this|do you use") < m.index("who_answered(words)"))
print(f"{good}/{good + len(bad)}" + (" BAD" if bad else ""))
