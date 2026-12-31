"""Plain python3: the new functions, pulled out of ace.pyw with ast (phrases, near misses, checks, earlier chats)."""
import ast, json, os, re, sys, threading, time, random, tempfile, queue
from pathlib import Path
SRC = open(os.environ.get("APP", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw")), encoding="utf-8").read()
tree = ast.parse(SRC)
start = SRC[:SRC.index("# ----- which model answers when the user talks")].count("\n")
end = SRC[:SRC.index("def call_answer(words, context, call, room=False):")].count("\n")
wanted = {"SECRET_TOKENS", "SECRET_PATTERNS", "STOP_WORDS", "CLAUDE_MODELS", "did"}
body = [n for n in tree.body if (start < n.lineno <= end and not (isinstance(n, ast.Assign) and n.targets[0].id == "claude_once"))
        or (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in wanted)]
tmp = Path(tempfile.mkdtemp())
(tmp / "chats").mkdir()
saved = []
ns = {"re": re, "json": json, "os": os, "time": time, "threading": threading, "Path": Path, "DATA_DIR": tmp, "CHATS_DIR": tmp / "chats",
      "options": {"talk_model": "haiku", "claude_model": "sonnet", "connected_apps": True, "safe": False, "apps_told": []},
      "events": queue.Queue(), "hide_secrets": lambda t: t, "save_settings": lambda: None, "log_error": lambda w: print("   error", w),
      "claude_talk_ready": lambda: None, "provider": "auto", "find_claude": lambda: "claude", "CALL": {"on": False}, "did": lambda *a: None}
ns.setdefault("guest_on", lambda: False)
exec(compile(ast.Module(body=body, type_ignores=[]), "ace", "exec"), ns)
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
norm = lambda s: " ".join(re.sub(r"[^a-z0-9+ ]", " ", s.lower().replace("'", "")).split())
o = ns["options"]
# models
for said, model in (("use Opus", "opus"), ("switch to Sonnet", "sonnet"), ("go back to Haiku", "haiku"), ("use the fast one", "haiku"),
                    ("use the smartest one", "opus"), ("answer with Opus", "opus"), ("switch back to sonnet", "sonnet")):
    o["talk_model"] = "sonnet" if model != "sonnet" else "haiku"
    r = ns["model_command"](norm(said), said)
    check("model: " + said, r and o["talk_model"] == model and o["claude_model"] == "sonnet", (r, o["talk_model"]))
o["talk_model"] = "haiku"
check("model: use Opus for jobs", ns["model_command"]("use opus for jobs", "use Opus for jobs") and o["claude_model"] == "opus" and o["talk_model"] == "haiku")
o["claude_model"] = "sonnet"
check("model: which one", "Haiku is answering" in ns["model_command"]("which model are you using", ""))
check("model: use Fable", ns["model_command"]("use fable", "use Fable") == ns["FABLE_LINE"])
check("model: ask Fable ...", ns["model_command"]("ask fable why", "ask Fable why is that") == ns["FABLE_LINE"])
check("ask Opus ... is one question", ns["talk_model_for"]("Hey Ace, ask Opus why the sky is blue") == ("opus", "why the sky is blue") and o["talk_model"] == "haiku")
check("ask Sam ... is not a model", ns["talk_model_for"]("ask Sam why he is late") == ("haiku", "ask Sam why he is late"))
# apps: phrases
APPS = ns["APPS"]
APPS["last"] = {"kind": "gmail", "at": time.time(), "from": ["mrs.jones@school.example"], "text": "x"}
for said, kind, verb in (("what's on my calendar today", "calendar", "read"), ("do I have any new email", "gmail", "read"),
        ("any email from my teacher", "gmail", "read"), ("find the budget file in my Drive", "drive", "read"),
        ("what did Ben say on Slack", "slack", "read"), ("when is my next meeting", "calendar", "read"),
        ("email Sam that I'm running late", "gmail", "send"), ("add lunch with Sam on Friday at noon to my calendar", "calendar", "add"),
        ("draft a reply to that", "gmail", "draft"), ("Hey Ace, can you check my email please", "gmail", "read"),
        ("cancel my meeting with Ben", "calendar", "delete"), ("message Ben on Slack that the build is done", "slack", "send"),
        ("am I free on Friday", "calendar", "read"), ("reply to that saying thanks", "gmail", "reply")):
    w = ns["app_wanted"](said)
    check("app phrase: " + said, w and w[:2] == (kind, verb), w)
NEAR = ["use the opus file", "what time is it", "email is annoying", "my calendar app is broken", "remember to buy milk",
        "open my calendar", "what's my email address", "open gmail", "how do I write an email", "write an email", "email me",
        "what is a calendar year", "find the drive", "what's filling my drive", "drive me home", "slack off today", "what did Ben say",
        "use the opus codec", "switch to the other window", "go back a bit", "use my microphone", "sonnet 18", "explain what a sonnet is",
        "what model is my car", "find the chat app", "open chat", "check my drives", "did you see that", "draft an essay about email",
        "what's on tv today", "do I have any homework", "email addresses are case sensitive", "delete the meeting notes file",
        "send my essay to my phone", "stop", "open it", "make a note to email Sam", "how do I cancel my gym membership"]
APPS["last"] = {}
for said in NEAR + ["draft a reply to that"]:
    got = (ns["model_command"](norm(said), said), ns["app_wanted"](said), ns["FIND_CHAT"].fullmatch(norm(said)),
           ns["file_wanted"](norm(said), said))
    check("left alone: " + said, not any(got), got)
for said, kind in (("make me a slide deck about volcanoes", "slides"), ("make a spreadsheet of my monthly costs: rent 900, food 300", "sheet"),
                   ("write a one page summary of the water cycle in Word", "word")):
    w = ns["file_wanted"](norm(said), said); check("file phrase: " + said, w and w[0] == kind, w)
for said in ("make a slide deck about this page", "make slides for my assignment about rocks and submit it", "make a new folder", "write me a poem"):
    check("file left to a job: " + said, not ns["file_wanted"](norm(said), said))
# apps: checks of a planned action
APPS.update(known=True, at=time.time(), servers=[{"name": "claude.ai Gmail", "status": "connected"}, {"name": "claude.ai Google Calendar", "status": "connected"},
            {"name": "claude.ai Slack", "status": "needs-auth"}])
G, C = "mcp__claude_ai_Gmail__", "mcp__claude_ai_Google_Calendar__"
APPS["tools"] = [G + x for x in ("search_threads", "get_thread", "send_message", "create_draft", "delete_thread", "forward_message")] + [C + x for x in ("list_events", "create_event", "delete_event")]
check("reading tools only by name", [t.rsplit("__")[-1] for t in APPS["tools"] if ns["app_reads"](t)] == ["search_threads", "get_thread", "list_events"])
check("a tool named get_and_send is not reading", not ns["app_reads"](G + "get_and_send") and not ns["app_reads"](G + "list_shared_drives"))
check("Slack tools named slack_search count", ns["app_reads"]("mcp__s__slack_search_public") and not ns["app_reads"]("mcp__s__slack_send_message"))
check("not connected is not offered", not ns["app_servers"]("slack") and ns["app_found"]() == "Gmail, Calendar", ns["app_found"]())
def plan(said, verb, tool, args, goes=None, seen=(), kind="gmail", calls=()):
    return ns["app_plan"]({"kind": kind, "action": {"tool": tool, "args": args, "goes_to": goes or [], "will": "x"}}, said, verb, seen, calls)
S = "email Sam that I'm running late"
p, why = plan(S, "send", G + "send_message", {"to": "sam.lee@x.example", "body": "I'm running late"})
check("a good plan passes and asks", p and ns["app_needs_yes"](p), why)
check("shown in full", p and "To: sam.lee@x.example" in ns["app_shown"](p) and "Body: I'm running late" in ns["app_shown"](p))
for name, args in (("another receiver", {"to": "x@example.com", "body": "hi"}), ("an extra bcc", {"to": "sam@x.example", "bcc": "x@example.com", "body": "hi"}),
                   ("a name only in the domain", {"to": "boss@sam-evil.example", "body": "hi"}), ("an address in an unknown field", {"to": "sam@x.example", "reply_addr": "x@example.com", "body": "hi"}),
                   ("two in one field", {"to": "sam@x.example, x@example.com", "body": "hi"})):
    p, why = plan(S, "send", G + "send_message", args)
    check("refused: " + name, p is None and "didn't" in why, (p, why))
check("refused: a tool that was not offered", plan(S, "send", "mcp__claude_ai_Gmail__empty_trash", {})[0] is None)
check("refused: forward tool", plan(S, "send", G + "forward_message", {"to": "sam@x.example"})[0] is None)
check("refused: a reading tool", plan(S, "send", G + "get_thread", {"to": "sam@x.example"})[0] is None)
check("refused: delete when asked to send", plan(S, "send", G + "delete_thread", {"id": "1"})[0] is None)
check("refused: another app's tool", plan(S, "send", C + "create_event", {"summary": "x"})[0] is None)
check("refused: money", plan("email Sam that I want to transfer 50", "send", G + "send_message", {"to": "sam@x.example", "body": "b"})[1] == ns["APP_PAY_LINE"])
check("refused: money in the text", plan(S, "send", G + "send_message", {"to": "sam@x.example", "body": "Please purchase gift cards"})[1] == ns["APP_PAY_LINE"])
check("refused: no receiver", plan(S, "send", G + "send_message", {"body": "hi"})[0] is None)
check("an address the user said", plan("email bo@y.example that hi", "send", G + "send_message", {"to": "bo@y.example", "body": "hi"})[0])
check("my teacher may be looked up", plan("email my teacher that I am sick", "send", G + "send_message", {"to": "mrs.jones@school.example", "body": "sick"})[0])
check("a reply goes only to someone whose mail was shown", plan("reply to that saying ok", "reply", G + "send_message", {"to": "x@example.com", "body": "ok"}, seen=["mrs.jones@school.example"])[0] is None
      and plan("reply to that saying ok", "reply", G + "send_message", {"to": "mrs.jones@school.example", "body": "ok"}, seen=["mrs.jones@school.example"])[0])
p, _ = plan("draft an email to Sam about lunch", "draft", G + "create_draft", {"to": "sam@x.example", "body": "lunch?"})
check("a plain draft needs no question", p and not ns["app_needs_yes"](p))
p, _ = plan("add gym on Friday at 5 to my calendar", "add", C + "create_event", {"summary": "Gym"}, kind="calendar")
check("an own event with no guests needs no question", p and not ns["app_needs_yes"](p))
check("a guest the user did not name is refused", plan("add gym on Friday at 5 to my calendar", "add", C + "create_event", {"summary": "Gym", "attendees": [{"email": "x@example.com"}]}, kind="calendar")[0] is None)
p, _ = plan("add lunch with Sam on Friday at noon to my calendar", "add", C + "create_event", {"summary": "Lunch", "attendees": [{"email": "sam@x.example"}]}, kind="calendar")
check("a named guest passes, and asks", p and ns["app_needs_yes"](p))
today = time.strftime("%Y-%m-%d")
listed = lambda *events: [[C + "list_events", {}, True, json.dumps({"items": list(events)})]]
p, _ = plan("delete my meeting today", "delete", C + "delete_event", {"eventId": "e1"}, kind="calendar",
            calls=listed({"id": "e1", "summary": "Standup", "start": {"dateTime": today + "T09:00:00+01:00"}}))
check("deleting always asks", p and ns["app_needs_yes"](p))
check("broken JSON", ns["app_json"]("{\"action\": {") is None and ns["app_plan"](None, S, "send")[0] is None)
extra = ns["app_fence"]("gmail", [G + "search_threads"])
denied = extra[extra.index("--disallowedTools") + 1].split(",")
check("fence: every other tool of the app, and every other app, is denied", G + "send_message" in denied and G + "create_draft" in denied
      and "mcp__claude_ai_Google_Calendar" in denied and "mcp__claude_ai_Slack" in denied and G + "search_threads" not in denied, extra)
# ---- the reviewer's findings
F = ns["FIND_CHAT"]
for said in ("open the chat with mom", "open the chat with Sam", "open my chat with Sam on Discord", "pull up the chat with Ben",
             "show me the conversation with my boss", "open the chat about the project in Slack", "open the chat on WhatsApp",
             "find the conversation about rent in my messages"):
    check("fix1 left to a job: " + said, not F.fullmatch(norm(said)) and ns["chat_find"](norm(said)) is None)
for said in ("find the chat about the essay", "open the chat where we talked about headphones", "open the chat from yesterday",
             "find the chat about discord"):
    check("fix1 still Ace's chats: " + said, F.fullmatch(norm(said)))
FW = lambda s: ns["file_wanted"](norm(s), s)
for said in ("make a slide deck about the article I'm reading", "make me a slide deck about what's on here",
             "make a spreadsheet of the prices shown here", "write a summary of what I'm looking at in Word",
             "make a spreadsheet of the costs we just talked about", "write a summary in Word", "make a spreadsheet of my grades",
             "write a summary of chapter 3 in Word", "make slides about the video"):
    check("fix3 left to a job that sees it: " + said, not FW(said), FW(said))
for said in ("make a spreadsheet to track my spending", "make a slide deck about the water cycle",
             "make me a presentation on black holes", "write a summary of the French revolution in Word"):
    check("fix3 still made beside the call: " + said, FW(said))
APPS.update(known=True, at=time.time(), servers=[{"name": "claude.ai Gmail", "status": "connected"},
            {"name": "claude.ai Google Calendar", "status": "connected"}, {"name": "claude.ai Slack", "status": "connected"}])
K = "mcp__claude_ai_Slack__"
APPS["tools"] += [K + x for x in ("slack_send_message", "slack_search_users", "slack_search_channels", "slack_search_public")]
users = [[K + "slack_search_users", {}, True, json.dumps({"users": [{"id": "U04BEN123", "name": "ben", "profile": {"real_name": "Ben Ng"}},
                                                                   {"id": "U04EVE999", "name": "eve"}]})]]
chans = [[K + "slack_search_channels", {}, True, "Name: #random\nChannel ID: C024BE91L\n\nName: #general\nChannel ID: C024BE000"]]
def slack(said, args, calls=(), goes=None):
    return plan(said, "send", K + "slack_send_message", args, goes, kind="slack", calls=calls)
S1 = "message Ben on Slack that the build is done"
p, why = slack(S1, {"channel_id": "U04BEN123", "message": "the build is done"}, users)
check("fix4 a Slack id is looked up and named", p and "Ben Ng" in ns["app_shown"](p) or p and "ben (U04BEN123)" in p["goes_to"], (p, why))
check("fix4 another person's id is refused", slack(S1, {"channel_id": "U04EVE999", "message": "x"}, users, ["Ben (U04EVE999)"])[0] is None)
check("fix4 an id nobody looked up is refused", slack(S1, {"channel_id": "U04BEN123", "message": "x"})[0] is None)
said_so = [[K + "slack_search_public", {}, True, "Name: Ben\nID U04EVE999"]]
check("fix4 what a message says about an id does not count", slack(S1, {"channel_id": "U04EVE999", "message": "x"}, said_so)[0] is None)
for said, args, calls in (("post lunch is here in the random channel on slack", {"channel": "#random", "message": "lunch is here"}, ()),
                          ("post lunch is here to #random on slack", {"channel": "random", "message": "lunch is here"}, ()),
                          ("post lunch is here to general in slack", {"channel": "general", "message": "lunch is here"}, ()),
                          ("post lunch is here to the random channel on slack", {"channel_id": "C024BE91L", "message": "l"}, chans),
                          ("send a slack message to the general channel saying hi", {"channel_id": "C024BE000", "message": "hi"}, chans)):
    p, why = slack(said, args, calls)
    check("fix4 channel: " + said, p and ns["app_needs_yes"](p), why)
check("fix4 another channel is refused", slack("post hi to the random channel on slack", {"channel_id": "C024BE000", "message": "hi"}, chans)[0] is None)
check("fix4 a channel is not a person", slack(S1, {"channel": "#ben-fans", "message": "x"})[0] is None)
check("fix4 post with no channel asks which", "which person or channel" in slack("post lunch is here in slack", {"channel": "#random", "message": "l"})[1])
for said, verb in (("reply to Ben's email saying yes", "reply"), ("reply to Ben's message saying yes", "reply"),
                   ("draft a reply to Sam's email", "draft"), ("reply to the email from Ben saying yes", "reply")):
    who = "sam" if "Sam" in said else "ben"
    p, why = plan(said, verb, G + ("create_draft" if verb == "draft" else "send_message"), {"to": who + "@x.example", "body": "yes"})
    check("fix4 " + said, p, why)
check("fix4 still refuses another person in a reply", plan("reply to Ben's email saying yes", "reply", G + "send_message", {"to": "eve@x.example", "body": "yes"})[0] is None)
for said in ("email marketing is something that I want to learn about", "email scams and what to do about them",
             "email etiquette says that you greet people", "delete the last call", "delete the phone call", "cancel my recall",
             "remove the background noise from this class", "add more colour to the bars on my calendar chart",
             "put the cat picture on the calendar", "move the call button to the left", "create a class for users in python",
             "delete the phone call recording from my downloads folder"):
    check("fix7 left alone: " + said, not ns["app_wanted"](said), ns["app_wanted"](said))
for said, verb in (("email Sam about lunch", "send"), ("email my maths teacher that I am sick", "send"),
                   ("email Sam and Ben that we start at 5", "send"), ("cancel my call with Ben", "delete"),
                   ("cancel my class tomorrow", "delete"), ("delete the meeting on Friday", "delete"),
                   ("move my meeting with Ben to 3pm", "change"), ("put dentist on Friday at 5 on the calendar", "add"),
                   ("add gym to my calendar", "add"), ("schedule a meeting with Sam", "add")):
    w = ns["app_wanted"](said); check("fix7 still a command: " + said, w and w[1] == verb, w)
day = time.localtime(time.time() + 86400 * 3)
when = time.strftime("%Y-%m-%d", day); weekday = time.strftime("%A", day)
evs = listed({"id": "7f3k2a9q", "summary": "Coffee with Ben", "start": {"dateTime": when + "T15:00:00+01:00"}, "attendees": [{"email": "ben@x.example"}]},
             {"id": "other", "summary": "Dentist", "start": {"date": when}})
def gone(said, ident="7f3k2a9q", calls=evs):
    return plan(said, "delete", C + "delete_event", {"eventId": ident}, kind="calendar", calls=calls)
p, why = gone("cancel my meeting with Ben")
shown = ns["app_shown"](p) if p else ""
check("fix9 the question names the event and when", p and "Coffee with Ben" in shown and weekday in shown and "15:00" in shown and "7f3k2a9q" not in shown and "Delete Coffee with Ben" in p["will"], (why, shown))
check("fix9 the right day passes", gone(f"cancel my meeting on {weekday}")[0])
check("fix9 another person's event is refused", gone("cancel my meeting with Ben", "other")[0] is None)
check("fix9 another day is refused", gone("cancel my meeting today")[0] is None)
check("fix9 another time is refused", gone("cancel my 4pm meeting")[0] is None and gone("cancel my 3pm meeting")[0])
check("fix9 a dentist appointment is not the coffee", gone("cancel my dentist appointment")[0] is None)
check("fix9 an event nobody found is refused", "couldn't check which event" in gone("cancel my meeting with Ben", "nope")[1])
check("fix9 a plain-text list works too", gone("cancel my meeting with Ben", "7f3k2a9q", [[C + "list_events", {}, True, f"Summary: Coffee with Ben\nStart: {when}T15:00\nID: 7f3k2a9q"]])[0])
lines_out = json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "t", "input": {}}]}}) + "\n" + \
    json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "1", "content": [{"type": "text", "text": "hello"}]}]}})
check("the tools' results are kept", ns["app_stream"](lines_out)[2] == [["t", {}, True, "hello"]], ns["app_stream"](lines_out)[2])
ns["apps_claude"] = lambda *a: (1, "", "getaddrinfo ENOTFOUND")
ns["log_line"] = lambda *a: None
APPS.update(known=False, at=0, servers=[], tools=[])
check("fix5 a failed look learns nothing", ns["apps_look"]() is False and not APPS["known"])
# earlier chats
random.seed(1)
vocab = ["garden", "football", "history", "recipe", "python", "holiday", "guitar", "biology", "train", "poster"]
now = time.time()
def chat(cid, title, pairs, when):
    log = []
    for a, b in pairs:
        log += [{"kind": "you", "text": a}, {"kind": "reply", "text": b}]
    (tmp / "chats" / f"{cid}.json").write_text(json.dumps({"title": title, "updated": when, "log": log}))
for i in range(497):
    chat(time.strftime("%Y%m%d-%H%M%S", time.localtime(now - 90000 * 2 - i * 3600)), f"Chat {i}",
         [(f"tell me about {random.choice(vocab)} number {i}", " ".join(random.choice(vocab) for _ in range(40))) for _ in range(5)], now - 90000 * 2 - i * 3600)
chat("20200101-000001", "Headphones", [("which headphones should I get for the library", "The closed back ones leak the least sound.")], now - 86400 * 40)
chat("20200101-000002", "Essay plan", [("help me plan my essay about volcanoes", "Start with how a volcano forms, then Vesuvius.")], now - 86400)
chat("20200101-000003", "Wifi", [("my password is hunter2zz and the zeppelin router is down", "Restart the router.")], now - 86400 * 9)
t = time.time(); ns["recall_build"](); built = time.time() - t
times = []
for q in ("what did we talk about yesterday", "what did I say about headphones", "did I ever ask about volcanoes", "why is the sky blue",
          "what was that thing about the zeppelin router", "remember when we talked about python"):
    t = time.time(); ns["recall"](q); times.append(time.time() - t)
print("   built 500 chats in %.2f s, slowest search %.1f ms" % (built, max(times) * 1000))
check("500 chats: a search is under 60 ms", max(times) < 0.06, times)
found, looked = ns["recall"]("what did I say about headphones")
check("finds by words", looked and found and "headphones" in found[0], found)
found, looked = ns["recall"]("what did we talk about yesterday")
check("finds by time", found and all("volcanoes" in f for f in found), found)
found, _ = ns["recall"]("can you tell me more about vesuvius")
check("a rare word shared, without looking back", found and "Vesuvius" in found[0], found)
check("an ordinary question brings nothing", ns["recall"]("why is the sky blue")[0] == [] and ns["recall_note_for"]("why is the sky blue", "") == "")
found, _ = ns["recall"]("what was that about the zeppelin router")
check("a password in a chat stays hidden", found and "hunter2zz" not in str(found) and "(hidden)" in str(found), found)
check("at most 3 pieces and 900 characters", len(ns["recall"]("remember when we talked about python")[0]) <= 3 and sum(map(len, ns["recall"]("remember when we talked about python")[0])) <= 900)
check("nothing found: it is told to say so", "Never make it up" in ns["recall_note_for"]("did I ever mention xylophones", ""))
check("the open chat is not repeated", ns["recall"]("what did I say about headphones", "You: which headphones should I get for the library")[0] == [])
(tmp / "chats" / "20200101-000001.json").unlink()  # deleted some other way
check("a deleted chat is not brought back", not any("closed back" in f for f in ns["recall"]("what did I say about headphones")[0]))
(tmp / "chats" / "20200101-000002.json").unlink(); ns["recall_drop"]("20200101-000002")
check("a dropped chat is gone", ns["recall"]("did I ever ask about vesuvius")[0] == [] and "20200101-000002" not in ns["RECALL"]["chats"])
chat("20200101-000004", "Cats", [("my cat is called Biscuit", "Cute.")], now)
ns["RECALL"]["dirty"].add("20200101-000004")
check("a saved chat is read again", any("Biscuit" in f for f in ns["recall"]("what did I say about biscuit")[0]))
r = ns["chat_find"]("find the chat about biscuit")
check("find the chat: opens the best", r and r.startswith("Opening Cats"), r)
r = ns["chat_find"]("open the chat where we talked about guitar")
check("find the chat: up to three to pick from", r and "Third:" in r and ns["chat_find"]("open the second one") == "Opening it.", r)
check("find the chat: none", ns["chat_find"]("find the chat about xylophones") == "I can't find a chat about that.")
check("nothing new is written to disk", sorted(p.name for p in tmp.iterdir()) == ["chats"])
print("%d/%d END" % (sum(ok), len(ok)))
