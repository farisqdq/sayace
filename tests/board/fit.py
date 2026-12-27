# Ordinary long product names and three shops: nothing on the cards ends in "..." and every price is shown.
from pure import *
from PIL import ImageDraw as Pen
wrote, real = [], Pen.ImageDraw.text
Pen.ImageDraw.text = lambda self, xy, text, *a, **k: (wrote.append(str(text)), real(self, xy, text, *a, **k))[1]
MORE = "with a very long explanation that keeps going on and on about all the details anyone might want"
page = "https://good.test/page"
CARDS = [
    {"card": "price", "items": [{"shop": "Sony Store official website with free shipping", "price": "$449.99", "url": page + "1"},
                                {"shop": "Amazon", "price": "$398", "url": page + "2"}, {"shop": "Best Buy", "price": "$429.99", "url": page + "3"}]},
    {"card": "facts", "items": [["Noise cancelling", "Adaptive, twelve microphones, optimizer"], ["Battery life", "Up to 30 hours with cancelling on"],
                                ["Charging", "3 minutes gives 3 hours"], ["Weight", "254 grams"], ["Bluetooth", "5.3 with LDAC, AAC, SBC and LC3"],
                                ["Folding", "Folds again, with a magnetic case"]]},
    {"card": "chart", "title": "Battery life compared with other popular headphones", "unit": "hours", "url": page + "3",
     "bars": [["Sony WH-1000XM6 noise cancelling", 30], ["Bose QuietComfort Ultra second generation", 30], ["Apple AirPods Max USB-C", 20], ["Sennheiser Momentum 4", 60]]},
    {"card": "good_bad", "good": ["Best in class noise cancelling on planes and trains", "Very comfortable for long listening sessions", "Folds again with a smaller case"],
     "bad": ["Expensive compared with the older model", "No water resistance rating at all", "Touch controls can be fiddly in the cold"]},
    {"card": "note", "text": "The older XM5 is still sold for much less and is nearly as good for most people."},
    {"card": "list", "title": "Also worth a look", "items": [{"name": "Bose QuietComfort Ultra Headphones", "detail": "a touch comfier " + MORE[:60], "price": "$429", "url": page + "4"},
                                                            {"name": "Sennheiser Momentum 4", "detail": "twice the battery", "price": "$299", "url": page + "5"}]},
    {"card": "sources", "items": [{"name": "Sony", "url": page + "1"}, {"name": "RTINGS", "url": page + "3"}, {"name": "The Verge long review of the headphones", "url": page + "4"}]},
]
for width, height, call in ((1920, 1080, False), (1920, 1080, True), (1280, 800, False), (1280, 800, True), (2560, 1440, True)):
    run = ns["board_new"]("look", "Sony WH-1000XM6")
    for data in CARDS:
        ns["board_card"](run, data)
    run["hero"] = Image.new("RGB", (1200, 800), "#334")
    strip = (width // 2 - 190, height - 227, width // 2 + 190, height - 70) if call else None
    fake = types.SimpleNamespace(width=width, height=height, strip=strip, homes={}, cache={}, motion=False, middle=None, run=run)
    scene = ns["Board"].scene(fake)
    wrote.clear()
    fake.cache = {}
    cards, plan = scene["cards"], ns["board_layout"](width, height, strip)
    # only what is on the pictures that are actually put up
    shown = {}

    def draw(card, w, h, s, lit=False):
        start = len(wrote)
        picture = ns["board_card_image"](card, w, h, s, lit)
        if picture is not None:
            shown[id(picture)] = wrote[start:]
        return picture
    placed = ns["board_pack"](list(run["cards"].items()), plan, dict(fake.homes), draw)
    words = [t for _x, _y, picture in placed.values() for t in shown[id(picture)]]
    cut = [t for t in words if t.endswith("...")]
    prices = [p for p in ("$449.99", "$398", "$429.99") if p not in words]
    name = f"{width}x{height}{' in a call' if call else ''}"
    print("PASS" if not cut else "FAIL", name, "nothing ends in ...", cut)
    print("PASS" if not prices else "FAIL", name, "all three prices shown", prices)
    print("PASS" if len(placed) == len(run["cards"]) else "FAIL", name, "every card shown", sorted(set(run["cards"]) - set(placed)))
