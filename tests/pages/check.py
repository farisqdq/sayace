"""What the two scripts and page_items make of each layout, checked."""
import ast, json, re, sys, pathlib, urllib.parse, hashlib
here = pathlib.Path(__file__).parent
src = (here.parents[1] / "screen_answer.pyw").read_text(encoding="utf-8")
want = {"page_items", "price_of", "price_limit", "fits_price", "item_print", "item_key", "page_trouble", "watch_overlap"}
ns = {"re": re, "urllib": urllib, "hashlib": hashlib, "json": json}
import urllib.parse
for node in ast.parse(src).body:
    name = getattr(node, "name", None) or (getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) else "")
    if name in want or name == "MONEY_SHOWN":
        exec(compile(ast.Module([node], []), "ace", "exec"), ns)
out = json.loads((here / "out.json").read_text())
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
show = "-v" in sys.argv
for name, got in out.items():
    title, text, address = got["article"]
    body = got["watch"][3]
    items, info = ns["page_items"](f"<title>{got['watch'][1]}</title>{body}", got["watch"][0])
    raw_items, raw_info = ns["page_items"]((here / f"{name}.html").read_text(encoding="utf-8"), got["watch"][0])
    got.update(items=items, info=info, raw=raw_items)
    if show: print("=====", name, got["ms"], "ms\n" + text, "\n--", [(i["text"], i["link"][-20:], i["price"]) for i in items])
def art(n): return out[n]["article"][1]
def lines(n): return art(n).split("\n")
def none(n, *words): return [w for w in words if w in art(n)]
def order(n, *words):
    at = [art(n).find(w) for w in words]; return all(a >= 0 for a in at) and at == sorted(at)
check("news: the story in order, headings and list kept", order("news", "Bridge to be rebuilt", "city council", "Engineers", "What happens next", "Shop owners", "Surveys start", "Building starts"), art("news"))
check("news: no menu, cookie, advert, share, comments, side, footer, hidden", not none("news", "MENUWORD", "COOKIEWORD", "ADWORD", "SHAREWORD", "COMMENTWORD", "SIDEWORD", "FOOTWORD", "HIDDENWORD"), none("news", "MENUWORD", "COOKIEWORD", "ADWORD", "SHAREWORD", "COMMENTWORD", "SIDEWORD", "FOOTWORD", "HIDDENWORD"))
check("blog: the post only", order("blog", "My sourdough", "city council", "starter warm", "Shop owners") and not none("blog", "SIDEWORD", "COMMENTWORD", "FOOTWORD"), art("blog"))
check("school reading: headings and both lists in order", order("school", "Chapter 4", "The membrane", "Water passes", "Sugar needs", "The nucleus", "Prophase", "Metaphase", "next section") and not none("school", "MENUWORD"), art("school"))
check("forum: every reply, no menu", all(f"Reply number {i}:" in art("forum") for i in range(6)) and not none("forum", "MENUWORD", "FOOTWORD"), art("forum"))
check("shop search: all four listings with prices, no menu or filter", all(w in art("shop") for w in ("Goodman", "Rheem", "fan motor", "Carrier", "$780.00")) and not none("shop", "MENUWORD", "FILTERWORD"), art("shop"))
check("grades: a row on a line", "Chemistry, not graded yet, -" in lines("grades") and "English, 87, B+" in lines("grades") and not none("grades", "MENUWORD"), art("grades"))
check("almost no text: under 200, falls back", len(art("empty")) < 200 and "Coming soon" in out["empty"]["words"], art("empty"))
check("many small divs: all five sentences, a split line joined, no side links", order("divs", "Water boils", "air presses", "pot for a few minutes", "pressure cooker", "Bakers") and not none("divs", "SIDEWORD", "MENUWORD"), art("divs"))
check("a whole page inside a form and a has-sidebar box is still read", order("wrapform", "city council", "Engineers", "Shop owners"), art("wrapform"))
check("the script is quick on every page", max(g["ms"] for g in out.values()) < 500, {n: g["ms"] for n, g in out.items()})
shop = out["shop"]["items"]
check("watch items, shop: one item per listing with link and price", [(i["text"].split()[0], i["price"]) for i in shop if i["link"]] == [("Goodman", "$1,450.00"), ("Rheem", "$780.00"), ("Condenser", "$89.99"), ("Carrier", "$2,100.00")], shop)
check("watch items, shop: links are absolute", all(i["link"].startswith("http://127.0.0.1:8476/itm/") for i in shop if i["link"]))
check("watch items, shop: menu and footer left out", not any("MENUWORD" in i["text"] or "FOOTWORD" in i["text"] for i in shop), shop)
check("watch items: the same from the rendered page and from the raw HTML (shop, grades, jobs, forum)",
      all([ns["item_print"](i) for i in out[n]["items"]] == [ns["item_print"](i) for i in out[n]["raw"]] for n in ("shop", "grades", "jobs", "forum")),
      {n: (out[n]["items"], out[n]["raw"]) for n in ("shop", "grades", "jobs", "forum") if [ns["item_print"](i) for i in out[n]["items"]] != [ns["item_print"](i) for i in out[n]["raw"]]})
jobs = out["jobs"]["items"]
check("watch items, jobs: one per job", [i["text"] for i in jobs if i["link"]] == ["HVAC installer Dallas, full time posted 3 days ago", "Dispatcher Remote, part time posted 5 days ago"], jobs)
check("counters and 'days ago' do not make an item new", ns["item_print"]({"text": "A job posted 3 days ago 12 applicants", "link": ""}) == ns["item_print"]({"text": "A job posted 4 days ago 30 applicants", "link": ""}))
check("a changed price does", ns["item_print"]({"text": "Fan $90", "link": ""}) != ns["item_print"]({"text": "Fan $80", "link": ""}))
g = out["grades"]["items"]
check("watch items, grades: rows", any(i["text"].startswith("Chemistry not graded yet") for i in g), g)
P = ns["price_of"]; L = ns["price_limit"]; F = ns["fits_price"]
check("prices: shipping, was and monthly left out", (P("Unit $1,450.00 +$45 shipping")[0], P("was $1200 now $850")[0], P("$40/mo or $900")[0], P("free shipping 300 dollars")[0], P("no money here")) == (1450.0, 850.0, 900.0, 300.0, None), [P("Unit $1,450.00 +$45 shipping"), P("was $1200 now $850")])
check("limits", (L("a condenser under 900 dollars"), L("below 50"), L("less than \u00a330"), L("$900 or less"), L("up to $1.5k"), L("new jobs"), L("my grade for 2 classes")) == ((900.0, True), (50.0, True), (30.0, True), (900.0, False), (1500.0, False), None, None), [L("a condenser under 900 dollars"), L("$900 or less"), L("up to $1.5k")])
check("over the limit does not fit, at it does not either for 'under'", [F({"text": f"x ${n}"}, (900.0, True)) for n in (899, 900, 901)] == [True, False, False])
T = ns["page_trouble"]
def trouble(body, title="T", status=200, at="http://x/page"):
    items, info = ns["page_items"](f"<title>{title}</title><body>{body}</body>", at); return T(status, at, items, info)
check("robot check", trouble("<p>Please verify you are human to continue.</p>") == "robot" and trouble("<p>x y z</p>", "Just a moment...") == "robot" and trouble("<p>no</p>", status=429) == "robot" and trouble("<p>Access Denied</p>") == "robot")
check("sign-in", trouble("<form><input type=password><p>Welcome back</p></form>") == "signin" and trouble("<p>Please log in</p>", status=401) == "signin")
check("gone, server error, empty", (trouble("<p>oh</p>", status=404), trouble("<p>oh dear</p>", status=502), trouble("")) == ("gone", "fail", "fail"))
check("an article that talks about captchas is not a robot check", trouble("<p>" + "The captcha was invented long ago to check you are human. " * 80 + "</p>") == "ok")
check("a long page with a sign-in box in the corner is fine", trouble("<input type=password><p>" + "Ordinary words about gardens. " * 100 + "</p>") == "ok")
print("%d/%d END" % (sum(ok), len(ok)))
