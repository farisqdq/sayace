# The board without Wine: prices only with a source, pictures that take turns, the links of single rows.
from pure import *
import time
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, "" if good else extra)
new, card, take = ns["board_new"], ns["board_card"], ns["board_take"]
say = lambda run, text: (take(run, {"say": text}, lambda n: None), [t for t, _a in run["say"]])[1]
def buying(kind="price"):
    run = new("look", "Steam Deck", buy=True)
    card(run, {"card": kind, "items": [{"shop": "Steam", "name": "Steam Deck", "price": "$399", "url": "https://a.test/x"}, {"shop": "Other", "name": "Other", "price": "$1,049.50", "url": ""}]})
    return run
run = buying()
check("a price with its page may be said", say(run, "It is $399 at Steam.") == ["It is $399 at Steam."])
check("nearly the same, said round, too", len(say(run, "About 400 dollars, then.")) == 2)
check("an amount in words cannot be checked: not said", len(say(run, "It's three hundred and ninety nine dollars.")) == 2)
check("another amount is not said", len(say(run, "Some shops have it for $249.")) == 2, run["say"])
check("the price without a page was not kept, so it is not said either", len(say(run, "The large one is $1,049.50.")) == 2, run["say"])
run = new("look", "Steam Deck", buy=True)
check("no price known: no amount is said", say(run, "It costs $399.") == [] and say(run, "It costs a few hundred dollars.") == [], run["say"])
check("words without money are said", len(say(run, "It weighs 2 pounds and runs games.")) == 1)
card(run, {"card": "facts", "items": [["Launch price", "$399"], ["Weight", "1.4 pounds"], ["Screen", "7.4 inch"]]})
check("a price in the facts without a source is left out", [k for k, _v in run["cards"]["facts"]["rows"]] == ["Weight", "Screen"], run["cards"])
check("nor in a note", not card(run, {"card": "note", "text": "It started at $399 in 2022."}) and "note" not in run["cards"])
card(run, {"card": "good_bad", "good": ["Great screen", "Only $399"], "bad": ["Heavy"]})
check("nor in what people say", run["cards"]["good_bad"]["good"] == ["Great screen"], run["cards"]["good_bad"])
run = buying(); take(run, {"say": "About $399 now, down from the $549 launch price.", "about": "price"}, lambda n: None)
check("an amount from nowhere next to the real one: said from the card", run["say"] == [("$399 at Steam.", "price")], run["say"])
run = new("look", "Deck", buy=True); card(run, {"card": "price", "items": [{"shop": "Valve", "version": "512 GB", "price": "$789", "url": "https://a.test/"}, {"shop": "Valve", "version": "1 TB", "price": "$949", "url": "https://a.test/b"}]})
check("two versions are told apart", [r["name"] for r in run["cards"]["price"]["rows"]] == ["Valve, 512 GB", "Valve, 1 TB"])
run = new("look", "best headphones under $100", buy=True)
card(run, {"card": "list", "items": [{"name": "A", "price": "$79", "url": "https://a.test/1"}]})
check("the amount the user named may be said", len(say(run, "These are the best under $100.")) == 1)
run = new("look", "Apple")
check("about something nobody buys, money is a fact like another", len(say(run, "It is worth 3 trillion dollars.")) == 1)
card(run, {"card": "facts", "items": [["Revenue", "$391 billion"], ["Founded", "1976"]]})
check("and stays on the card", len(run["cards"]["facts"]["rows"]) == 2)

amounts = ns["board_amounts"]
for text, want in {"$1,049.50": [1049.5], "399,99 \u20ac": [399.99], "\u20ac1.049,00": [1049], "USD 399": [399], "399 $ here": [399], "399.99 EUR": [399.99],
                   "1.5 million dollars": [1.5e6], "$2.5bn": [2.5e9], "from $40 to $1 200": [40, 1200], "CHF 25": [25], "7.4 inch, 512 GB, 2 pounds": [], "$79": [79]}.items():
    check("reads " + text, amounts(text) == want, amounts(text))
run = new("look", "TV", buy=True)
check("written another way, still without a source", not any(ns["board_money_ok"](run, t) for t in ("USD 399", "399 $", "399 \u20ac at MediaMarkt", "CHF 399", "2 million dollars")))
for price, line in (("399,99 \u20ac", "It is 399 euros."), ("\u20ac399,99", "It is \u20ac399.99."), ("\u20ac1.049,00", "It is 1049 euros."), ("USD 399", "It is $399.")):
    run = new("look", "TV", buy=True); card(run, {"card": "price", "items": [{"shop": "S", "price": price, "url": "https://a.test/"}]})
    check(f"{price} on the card, said as: {line}", ns["board_money_ok"](run, line))
run = new("look", "TV", buy=True)
card(run, {"card": "list", "title": "Now only $199", "items": [{"name": "TV for $299", "url": ""}, {"name": "One", "detail": "was $499, now $299", "price": "$299", "url": ""}, {"name": "Two", "detail": "$310, thin", "price": "$310", "url": "https://a.test/2"}]})
made = run["cards"]["list"]
check("a list: no amount without a source in a name, a detail or the title", made["title"] == "Top picks" and [(r["name"], r["detail"], r["price"]) for r in made["rows"]] == [("One", "", ""), ("Two", "$310, thin", "$310")], made)
picture = ns["board_card_image"](made, 300, 400, 1.0)
check("a row without an address leads nowhere, not to another row's page", [r[2] for r in picture.info["rows"]] == ["", "https://a.test/2"], picture.info["rows"])
card(run, {"card": "facts", "items": [["$499 launch", "2023"], ["Size", "55 inch"]]})
check("nor in the name of a fact", [k for k, _v in run["cards"]["facts"]["rows"]] == ["Size"])

own = ns["board_own_site"]
check("a shop's own site is known", all(own(*x) for x in (("Best Buy", "bestbuy.com"), ("Amazon", "amazon.co.uk"), ("Dyson, Special edition", "dyson.com"), ("Tom's Guide", "tomsguide.com"), ("Nintendo", "my.nintendo.com"), ("Best Buy Canada", "bestbuy.ca"))))
check("another site is told apart", not any(own(*x) for x in (("Best Buy", "tomsguide.com"), ("Valve", "tomshardware.com"), ("", "x.com"), ("Target", "co.uk"))))
run = new("look", "Switch 2", buy=True)
card(run, {"card": "price", "items": [{"shop": "Best Buy", "price": "$499", "url": "https://www.tomsguide.com/a"}, {"shop": "Amazon", "price": "$489", "url": "https://www.amazon.com/b"}]})
run["say"] = [("It is $499 at Best Buy.", "price")]
reply = ns["board_reply"](run)
check("a price from a review says where it is from", "- Best Buy: $499 (from tomsguide.com)" in reply and "- Best Buy, from tomsguide.com: https://www.tomsguide.com/a" in reply and "- Amazon: $489\n" in reply and "- Amazon: https://www.amazon.com/b" in reply, reply)

# pictures
def shade(n):
    image = Image.new("RGB", (400, 300), (20 + n * 22, 40, 60)); ImageDraw.Draw(image).rectangle((20 + n * 30, 50, 120 + n * 30, 200), fill="#ffffff"); return image
run = new("look", "Thing")
for n in range(4): ns["board_hero"](run, shade(n), f"https://p{n}.test/")
check("first in the middle, every second one on a card", run["hero"] is run["pictures"][0][0] and [k for k in run["cards"]] == ["photo0", "photo1"], list(run["cards"]))
ns["board_hero"](run, shade(1).resize((800, 600)), "https://again.test/")
check("the same picture in another size is not shown twice", len(run["pictures"]) == 4)
for n in range(4, 12): ns["board_hero"](run, shade(n), f"https://p{n}.test/")
check("no more than nine", len(run["pictures"]) == 9 == ns["BOARD_PICTURES"], len(run["pictures"]))
seen = []
for turn in range(10):
    run["turn"] = turn; seen.append(ns["board_middle"](run)[1])
check("five take turns in the middle", len(set(seen)) == 5 and seen[:5] == seen[5:] and seen[0] == "https://p0.test/", seen)
shown = {c["url"] for c in run["cards"].values()}
check("none of them is on a card at the same time", not shown & set(seen), shown)
run = new("look", "Seen"); run["hero"], run["box"] = shade(0), (0.1, 0.1, 0.5, 0.5)
for n in range(1, 4): ns["board_hero"](run, shade(n), f"https://p{n}.test/")
check("the camera's picture keeps its place and its outline", run["pictures"][0][0] is run["hero"] and ns["board_middle"](run)[2] == run["box"])
run["turn"] = 1
check("the outline is not put on another picture", ns["board_middle"](run)[2] is None and ns["board_middle"](run)[0] is not run["hero"])

# the pictures of a page
page = b'''<html><head><meta property="og:image" content="/og.jpg">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization","logo":"https://x.test/logo.png","image":"https://x.test/shop.png"},
{"@type":["Product","Thing"],"image":["https://x.test/1.jpg",{"@type":"ImageObject","url":"/2.jpg"},"http://x.test/3.jpg","https://x.test/4.jpg"]}]}</script>
<script type="application/ld+json">{broken</script></head></html>'''
got = ns["board_page_images"](page, "https://x.test/p", most=9)
check("a shop's product photos, not its logo, and only over https", got == ["https://x.test/og.jpg", "https://x.test/1.jpg", "https://x.test/2.jpg", "https://x.test/4.jpg"], got)
check("a site's own banner is not a picture of the thing", all(ns["board_og_image"](b'<meta property="og:image" content="https://x.test/' + name + b'">', "https://x.test/") == "" for name in (b"site-og-eng.jpg", b"logo.png", b"img/default.jpg", b"social-share.png")))
check("three a page at most", len(ns["board_page_images"](page, "https://x.test/p")) == 3)
deep = b'<script type="application/ld+json">' + b'{"@graph":[' * 3000 + b'</script>'
check("a page made to be deep does no harm", ns["board_page_images"](deep, "https://x.test/") == [])
began = time.time(); ns["board_page_images"](b'<script type="application/ld+json">' * 40000, "https://x.test/")
check("nor one with thousands of open tags", time.time() - began < 3, time.time() - began)

# the rows
run = new("look", "Thing", buy=True)
card(run, {"card": "price", "items": [{"shop": "One", "price": "$10", "url": "https://one.test/"}, {"shop": "Two", "price": "$12", "url": "https://two.test/"}, {"shop": "Three", "price": "$13", "url": "https://three.test/"}]})
for room in (400, 130, 95):
    picture = ns["board_card_image"](run["cards"]["price"], 300, room, 1.0)
    rows = picture.info["rows"]
    check(f"each shop on the card leads to its own page ({room} high)", rows and all(a[1] <= b[0] + 1 for a, b in zip(rows, rows[1:])) and rows[-1][1] <= picture.height and [r[2] for r in rows] == ["https://one.test/", "https://two.test/", "https://three.test/"][:len(rows)], rows)
print("bad:", bad)
