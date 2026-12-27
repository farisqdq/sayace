import os
# The phrases, checked in plain python: what starts the board, what follows it, and what must be left alone.
import ast, re, sys
src = open(os.environ.get("APP") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw"), encoding="utf-8").read()
ns = {"re": re}
want = {"BOARD_LEAD", "BOARD_NOT_THINGS", "board_start_words", "board_follow_words", "BOARD_CHATTER", "board_is_thing", "DOING",
        "SIDE_WORDS", "BESIDE_WORDS", "side_words", "call_control", "nameless", "WAKE_SAID", "WAKE_LOOSE", "ASKS", "NEW_CHAT", "POWER_SAID", "power_words", "_PC"}
for node in ast.parse(src).body:
    name = node.name if isinstance(node, ast.FunctionDef) else node.targets[0].id if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) else ""
    if name in want:
        exec(compile(ast.Module([node], []), "a", "exec"), ns)


def norm(said):  # as quick_command does it
    words = " ".join(re.sub(r"[^a-z0-9+ ]", " ", said.lower().replace("'", "")).split())
    words = re.sub(r"^((hey|okay|ok|yo) )?ace ", "", words)
    words = re.sub(r"^(hey |yo |please |can you |could you |would you |will you |go ahead and |just )+", "", words)
    return re.sub(r"( please| for me| real quick| right now| now| thanks| thank you| on (my|the|this) (computer|pc|laptop))+$", "", words).strip()


good = {"look it up": ("look", "it"), "Why don't you look it up?": ("look", "it"), "can you look that up": ("look", "it"),
        "look up the BUSY Bar": ("look", "the busy bar"), "look up the best headphones under 100 dollars": ("look", "the best headphones under 100 dollars"),
        "show me the iPhone 17 on the big screen": ("look", "the iphone 17"), "put that on the screen": ("look", "it"),
        "tell me everything about the Steam Deck": ("look", "the steam deck"), "Hey Ace, look up the Steam Deck please": ("look", "the steam deck"),
        "look the busy bar up": ("look", "the busy bar"), "let's brainstorm some ideas for a birthday party": ("ideas", "a birthday party"),
        "brainstorm ideas": ("ideas", ""), "give me some ideas for dinner": ("ideas", "dinner"),
        "what am I holding?": ("camera", ""), "what is this I'm holding": ("camera", ""), "what's in my hand": ("camera", ""),
        "what is this in my hand": ("camera", ""), "look at this": ("room", ""), "take a look at this": ("room", ""), "can you see this": ("room", "")}
misses = ["look up from your book", "show me my files", "what is this error on my screen", "look at the time", "what is this",
          "look up the score", "look up the weather", "what's the weather", "look up", "look it over", "look out", "look up to him",
          "show me the error on the screen", "show me my photos on the big screen", "put the tv on", "look up flights and email them to Sam",
          "look up cats on youtube", "look up the number in my contacts", "look at this file", "look at my screen", "what is this on my screen",
          "tell me everything about this page", "tell me about your day", "I looked it up yesterday", "can you see this page",
          "give me some ideas", "what are you holding", "look at this page and summarise it", "look up how to tie a tie", "look up today's news",
          "put that in my notes", "put it on the calendar", "show me how", "what's on the screen"]
bad = [(k, v, ns["board_start_words"](norm(k))) for k, v in good.items() if ns["board_start_words"](norm(k)) != v]
took = [(k, ns["board_start_words"](norm(k))) for k in misses if ns["board_start_words"](norm(k)) or ns["board_follow_words"](norm(k))]
print("PASS" if not bad else "FAIL", f"{len(good)} phrases start the right thing", bad)
print("PASS" if not took else "FAIL", f"{len(misses)} near misses are left alone", took)
follow = {"close that": "close", "close the board": "close", "thanks that's all": "close", "clear the screen": "close",
          "how much is it": "price", "open the first one": "open", "show me the reviews": "good_bad", "more": "more"}
bad = [k for k, v in follow.items() if (ns["board_follow_words"](norm(k)) or ("",))[0] != v]
print("PASS" if not bad else "FAIL", "follow-ups are understood", bad)

# small questions and ordinary sentences the review found being taken
more = ["put netflix on the big screen", "can you put youtube on the big screen", "put the game on the big screen", "put milk on the board",
        "show me the desktop on the big screen", "tell me everything about you", "tell me everything about yourself",
        "look up the headlines", "look up the train times", "look up movie showtimes", "look up the football results",
        "look up the match results", "look up gas prices near me", "look up the exchange rate", "look a bit further up",
        "look a little higher up"]
took = [(k, ns["board_start_words"](norm(k))) for k in more if ns["board_start_words"](norm(k))]
print("PASS" if not took else "FAIL", f"{len(more)} more near misses are left alone", took)
for k in ("look up the price of the steam deck", "show me the iphone 17 on the big screen", "look the busy bar up", "look up the best headphones under 100 dollars"):
    print("PASS" if ns["board_start_words"](norm(k)) else "FAIL", f"still a look-up: {k}")
chatter = ["thanks", "okay", "thank you", "mute", "volume up", "set a timer for 5 minutes", "cancel my timer", "forget it", "hang on",
           "im not sure", "never mind", "hold on a second", "um", "cool thanks", "stop", "what time is it", "lock the computer",
           "louder", "i dont know", "shut down", "go to sleep", "let me think"]
took = [k for k in chatter if ns["board_is_thing"](norm(k), k)]
print("PASS" if not took else "FAIL", f"{len(chatter)} answers to 'Look up what?' that are not things", took)
things = ["the busy bar", "steam deck", "busy bar by flipper devices", "the eiffel tower", "iphone 17", "sony headphones", "mechanical keyboards"]
lost = [k for k in things if not ns["board_is_thing"](norm(k), k)]
print("PASS" if not lost else "FAIL", f"{len(things)} names are taken as the answer", lost)
