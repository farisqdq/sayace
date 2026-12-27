# Cards never overlap, never leave the screen and never go under the call's window: three sizes, 1, 5 and 9 cards,
# long names and long texts.
from pure import *
LONG = "Extraordinarily long words like pneumonoultramicroscopicsilicovolcanoconiosis and then a great deal more of ordinary text " * 6


def cards(run, n, long):
    t = (lambda short: LONG if long else short)
    every = [
        {"card": "price", "items": [{"shop": t("Valve"), "price": "$549", "url": "https://a.test/x"}, {"shop": t("Amazon"), "price": "$579", "url": "https://b.test/y"}]},
        {"card": "facts", "items": [[t("Screen"), t("7.4 inch OLED, 90 Hz")], [t("Battery"), t("50 Wh")], ["Storage", t("512 GB")], ["Weight", "640 g"], ["Chip", t("AMD Zen 2")], ["Ports", "USB-C"]]},
        {"card": "chart", "title": t("Battery life"), "unit": "hours", "bars": [[t("LCD"), 5], [t("OLED"), 8], ["Ally", 4], ["Legion", 6]], "url": "https://a.test/c"},
        {"card": "good_bad", "good": [t("Great screen"), t("Huge library"), t("Comfortable")], "bad": [t("Heavy"), t("Short battery in big games"), t("Some games do not run")]},
        {"card": "note", "text": t("The LCD model is being phased out, so prices differ from shop to shop.")},
        {"card": "sources", "items": [{"name": t("Valve"), "url": "https://store.steampowered.com/steamdeck"}, {"name": t("IGN"), "url": "https://ign.com/a"}, {"name": "The Verge", "url": "https://theverge.com/b"}]},
        {"card": "wiki", "text": t("The Steam Deck is a handheld gaming computer developed by Valve."), "url": "https://en.wikipedia.org/wiki/Steam_Deck"},
        {"card": "list", "items": [{"name": t("Sony WH-CH720N"), "detail": t("light, good noise cancelling"), "price": "$99", "url": "https://a.test/1"}, {"name": t("Anker Q45"), "detail": t("long battery"), "price": "$79", "url": "https://a.test/2"}, {"name": t("JBL Tune 770"), "detail": t("punchy"), "price": "$89", "url": "https://a.test/3"}]},
    ]
    for data in every[:n]:
        ns["board_card"](run, data)
    if n > len(every):
        picture = Image.new("RGB", (600, 400), "#46566a")
        ns["board_hero"](run, picture, "https://first.test/")
        ns["board_hero"](run, picture, "https://a-very-long-host-name-for-a-picture-source.example.test/")


problems, shown = [], []
for width, height in ((1280, 800), (1920, 1080), (2560, 1440)):
    for n in (1, 5, 9, 12):
        for long in (False, True):
            for call in (False, True):
                ideas = n == 12
                run = ns["board_new"]("ideas" if ideas else "look", LONG[:90] if long else "Steam Deck")
                run["status"] = LONG if long else "Looking it up"
                if ideas:
                    for i in range(12):
                        ns["board_card"](run, {"card": "idea", "title": f"Idea {i} " + (LONG if long else ""), "line": LONG if long else "A short line about it."})
                else:
                    cards(run, n, long)
                    run["hero"] = Image.new("RGB", (1200, 800), "#334")
                    run["caption"] = LONG if long else "It is a handheld gaming PC."
                strip = (width // 2 - 230, height - 250, width // 2 + 230, height - 70) if call else None
                fake = types.SimpleNamespace(width=width, height=height, strip=strip, homes={}, cache={}, motion=False, middle=None, run=run)
                scene = ns["Board"].scene(fake)
                rects = {key: (x, y, x + p.width, y + p.height) for key, p, x, y, _u in scene["cards"]}
                p, x, y = scene["head"]
                rects["head"] = (x, y, x + p.width, y + p.height)
                if scene["hero"]:
                    p, x, y, _u = scene["hero"]
                    rects["hero"] = (x, y, x + p.width, y + p.height)
                p, x, y = scene["caption"]
                rects["caption"] = (x, y, x + p.width, y + p.height)
                if strip:
                    rects["call"] = strip
                if n == 1 and not ideas:
                    cam = ns["board_new"]("camera", LONG[:90] if long else "Mug")
                    cam["hero"], cam["caption"] = Image.new("RGB", (1200, 800), "#334"), LONG if long else "A mug."
                    big = ns["Board"].scene(types.SimpleNamespace(width=width, height=height, strip=strip, homes={}, cache={}, motion=False, middle=None, run=cam))
                    boxes = [(x, y, x + p.width, y + p.height) for p, x, y in (big["head"], big["hero"][:3], big["caption"])] + ([strip] if strip else [])
                    for i, A in enumerate(boxes):
                        if A[0] < 0 or A[1] < 0 or A[2] > width or A[3] > height or any(A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3] for B in boxes[i + 1:]):
                            problems.append((width, "camera", long, call, i, boxes))
                size = ns["board_layout"](width, height)["close"]
                rects["close"] = (size[0], size[1], size[0] + size[2], size[1] + size[2])
                keys = list(rects)
                for i, a in enumerate(keys):
                    A = rects[a]
                    if A[0] < 0 or A[1] < 0 or A[2] > width or A[3] > height:
                        problems.append((width, n, long, call, a, "off screen", A))
                    for b in keys[i + 1:]:
                        B = rects[b]
                        if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
                            problems.append((width, n, long, call, a, b, "overlap", A, B))
                count = len(scene["cards"])
                if not long:
                    shown.append((width, n, call, count, sorted(set(run["cards"]) - set(rects))))
print("PASS" if not problems else "FAIL", "no card, title, picture or call window overlaps another or leaves the screen (48 layouts)", problems[:8])
for row in shown:
    print("  %d wide, %d cards, call %s: %d shown, left out %s" % row)
