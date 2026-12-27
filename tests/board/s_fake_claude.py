# Stands in for Claude Code: reads the question and prints the JSON lines slowly, the way stream-json does.
import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
prompt = sys.stdin.read()
try:
    mode = open(os.path.join(here, "s_mode.txt")).read().strip()
except OSError:
    mode = "good"
open(os.path.join(here, "s_args.txt"), "w").write(json.dumps([sys.argv[1:], prompt]))


def out(event):
    print(json.dumps(event), flush=True)


def text(piece):
    out({"type": "stream_event", "event": {"type": "content_block_delta", "delta": {"type": "text_delta", "text": piece}}})


def line(data, pause=0.25):
    whole = json.dumps(data) + "\n"
    text(whole[:9])
    text(whole[9:])
    open(os.path.join(here, "s_beat.txt"), "w").write(str(time.time()))
    time.sleep(pause)


out({"type": "system", "subtype": "init"})
if mode == "offline":
    out({"type": "result", "subtype": "error", "is_error": True, "result": "API Error: Unable to connect to API (ENOTFOUND)"})
    sys.exit(1)
if mode == "limit":
    out({"type": "result", "subtype": "success", "is_error": True, "result": "You've hit your session limit. It resets 9pm."})
    sys.exit(1)
if "Brainstorm ideas" in prompt:
    more = "Give different ones" in prompt
    line({"subject": "A birthday party"})
    line({"say": "Here are a few to start with."})
    for i, name in enumerate(["Backyard cinema", "Taco bar", "Treasure hunt", "Photo corner", "Board game night", "Paint and snacks", "Karaoke"]):
        line({"card": "idea", "title": name + (" again" if more else ""), "line": "A short concrete line about " + name.lower() + " for the party."}, 0.05)
    out({"type": "result", "is_error": False, "result": "ok"})
    sys.exit(0)
if mode == "busy":
    line({"subject": "BUSY Bar", "buy": True})
    line({"say": "It's a little desk sign that says when you're busy."})
    line({"card": "price", "items": [{"shop": "BUSY shop", "price": "$199", "url": "https://good.test/page1"}, {"shop": "Adafruit", "price": "$219", "url": "https://good.test/page2"}]})
    line({"card": "facts", "items": [["Screen", "72 x 16 LED matrix"], ["Power", "USB-C and battery"], ["Wireless", "Wi-Fi and Bluetooth"], ["Smart home", "Works with Matter"], ["Controls", "Dial and buttons"]]})
    line({"card": "chart", "title": "Battery life", "unit": "hours", "bars": [["Full brightness", 6], ["Normal use", 12], ["Dimmed", 24]], "url": "https://good.test/page3"})
    line({"card": "good_bad", "good": ["Very clear across a room", "Open for your own apps", "Turns on Do Not Disturb"], "bad": ["A lot for a sign", "Modest battery"]})
    line({"card": "note", "text": "While the timer runs it can mute your phone and computer, so you are not pulled away."})
    line({"card": "list", "title": "Also worth a look", "items": [{"name": "Luxafor Flag", "detail": "a small busy light", "price": "$40", "url": "https://good.test/page4"}, {"name": "Tidbyt", "detail": "a pixel display", "price": "$180", "url": "https://good.test/page5"}]})
    line({"card": "sources", "items": [{"name": "BUSY Bar", "url": "https://good.test/page1"}, {"name": "The Verge", "url": "https://good.test/page3"}, {"name": "Hackster", "url": "https://good.test/page4"}]})
    out({"type": "result", "is_error": False, "result": "ok"})
    sys.exit(0)
line({"subject": "Steam Deck", "buy": True}, 0.1)
line({"say": "That's Valve's handheld gaming computer."}, 0.3)
if mode == "slow":
    for i in range(100):
        open(os.path.join(here, "s_beat.txt"), "w").write(str(time.time()))
        time.sleep(0.2)
page = "https://good.test/" + ("bad" if mode == "rubbish" else "page")
text("Searching now.\n```\n{not json}\n")
line({"card": "price", "items": [{"shop": "Valve", "price": "$549", "url": page + "1"}, {"shop": "Nowhere", "price": "$1"},
                                 {"shop": "Amazon", "price": "$579", "url": page + "2"}]})
line({"say": "It's $549 from Valve.", "about": "price"})
line({"card": "facts", "items": [["Screen", "7.4 inch OLED"], ["Storage", "512 GB"], ["Weight", "640 g"], ["Chip", "AMD Zen 2"]]})
line({"card": "chart", "title": "Battery", "unit": "hours", "bars": [["LCD", 5], ["OLED", 8]], "url": page + "3"})
line({"card": "chart", "title": "Made up", "bars": [["A", 1], ["B", 2]]})
line({"card": "good_bad", "good": ["Great screen", "Huge library"], "bad": ["Heavy"]})
line({"say": "People love the screen but say it's heavy.", "about": "good_bad"})
line({"card": "note", "text": "Control \x1b[31m\u202e characters are taken out."})
line({"card": "sources", "items": [{"name": "Valve", "url": page + "1"}, {"name": "Plain", "url": "http://not-https.test/"},
                                   {"name": "Guide", "url": page + "4"}]})
out({"type": "assistant", "message": {"content": [{"type": "text", "text": "{\"say\":\"do not repeat\"}"}]}})
out({"type": "result", "is_error": False, "result": "ok"})
