import os, sys, re, json
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ns = load(["CITE_WORDS", "WORKS_WORDS", "NO_SOURCES_WORDS", "MONTH_NAMES", "MLA_MONTHS", "GROUP_WORDS", "web_date", "person_name",
           "author_names", "page_facts", "day_words", "stopped", "cite_authors", "cite_mla", "cite_apa", "cite_missing", "works_cited"])
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
mla, apa, pf = ns["cite_mla"], ns["cite_apa"], ns["page_facts"]
ACC = [2026, 12, 25]
def src(**k):
    base = {"title": "Why Bees Matter", "authors": [["Smith", "Jane"]], "site": "Nature Today", "date": [2024, 3, 5], "url": "https://x.org/bees", "accessed": ACC}
    base.update(k); return base
def eq(name, got, want): check(name, got == want, "\n   got  %s\n   want %s" % (got, want))
U = "https://x.org/bees"
eq("1 mla one author", mla(src()), 'Smith, Jane. "Why Bees Matter." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("2 apa one author", apa(src()), 'Smith, J. (2024, March 5). Why Bees Matter. Nature Today. %s' % U)
two = [["Smith", "Jane"], ["Doe", "John Quincy"]]
eq("3 mla two", mla(src(authors=two)), 'Smith, Jane, and John Quincy Doe. "Why Bees Matter." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("4 apa two", apa(src(authors=two)), 'Smith, J., & Doe, J. Q. (2024, March 5). Why Bees Matter. Nature Today. %s' % U)
three = two + [["Roe", "Ann"]]
eq("5 mla three", mla(src(authors=three)), 'Smith, Jane, et al. "Why Bees Matter." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("6 apa three", apa(src(authors=three)), 'Smith, J., Doe, J. Q., & Roe, A. (2024, March 5). Why Bees Matter. Nature Today. %s' % U)
many = [["N%d" % i, "Al"] for i in range(25)]
out = apa(src(authors=many)); check("7 apa 25 authors: 19, dots, last", "N18, A., ... N24, A. (2024" in out and "N19," not in out, out)
eq("8 mla no author", mla(src(authors=[])), '"Why Bees Matter." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("9 apa no author", apa(src(authors=[])), 'Why Bees Matter. (2024, March 5). Nature Today. %s' % U)
org = [["World Health Organization", ""]]
eq("10 mla organisation", mla(src(authors=org)), 'World Health Organization. "Why Bees Matter." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("11 apa organisation", apa(src(authors=org)), 'World Health Organization. (2024, March 5). Why Bees Matter. Nature Today. %s' % U)
eq("12 mla no date", mla(src(date=None)), 'Smith, Jane. "Why Bees Matter." Nature Today, %s. Accessed 25 Dec. 2026.' % U)
eq("13 apa no date", apa(src(date=None)), 'Smith, J. (n.d.). Why Bees Matter. Nature Today. %s' % U)
eq("14 mla question title", mla(src(title="Are Bees Dying?")), 'Smith, Jane. "Are Bees Dying?" Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("15 apa question title", apa(src(title="Are Bees Dying?")), 'Smith, J. (2024, March 5). Are Bees Dying? Nature Today. %s' % U)
same = [["NASA", ""]]
eq("16 mla site equals author", mla(src(authors=same, site="NASA")), '"Why Bees Matter." NASA, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("17 apa site equals author", apa(src(authors=same, site="NASA")), 'Why Bees Matter. (2024, March 5). NASA. %s' % U)
eq("18 mla year only, no site", mla(src(date=[2024, 0, 0], site="")), 'Smith, Jane. "Why Bees Matter." 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("19 apa month only, hyphen name", apa(src(date=[2024, 5, 0], authors=[["Sartre", "Jean-Paul"]])), 'Sartre, J.-P. (2024, May). Why Bees Matter. Nature Today. %s' % U)
eq("20 mla quotes inside title", mla(src(title='The "Best" Bee', authors=[["King", "Martin Luther, Jr."]])), 'King, Martin Luther, Jr. "The \'Best\' Bee." Nature Today, 5 Mar. 2024, %s. Accessed 25 Dec. 2026.' % U)
eq("21 apa suffix", apa(src(authors=[["King", "Martin Luther, Jr."]])), 'King, M. L., Jr. (2024, March 5). Why Bees Matter. Nature Today. %s' % U)
eq("22 mla nothing but title and address", mla(src(authors=[], site="", date=None)), '"Why Bees Matter." %s. Accessed 25 Dec. 2026.' % U)
check("missing line", ns["cite_missing"](src(authors=[], date=None), "mla") == "The page shows no author or date, so I left those out." , ns["cite_missing"](src(authors=[], date=None), "mla"))
check("nothing missing", ns["cite_missing"](src(), "mla") == "")

wc = ns["works_cited"]([src(authors=[["Zed", "Amy"]]), src(authors=[], title="The Ant"), src(authors=[["Brown", "Bo"]])], "mla").split("\n")
check("works cited A to Z, 'The' ignored", [l[:8] for l in wc] == ['"The Ant', "Brown, B", "Zed, Amy"], wc)

# reading what a page says
def facts(meta=None, ld=None, title="", url=U):
    return pf({"meta": meta or {}, "ld": [json.dumps(x) for x in (ld or [])], "title": title, "url": url})
f = facts({"citation_author": ["Smith, Jane", "Doe, John"], "citation_title": ["A Study"], "citation_publication_date": ["2023/07/04"], "citation_journal_title": ["J. of Things"]})
check("scholarly tags", (f["authors"], f["title"], f["date"], f["site"]) == ([["Smith", "Jane"], ["Doe", "John"]], "A Study", [2023, 7, 4], "J. of Things"), f)
f = facts({"og:site_name": ["The Daily Bee"], "author": ["By Jane Q. Smith and Bob Lee"], "article:published_time": ["2024-03-05T10:00:00Z"]}, title="Bees are back | The Daily Bee")
check("meta author with 'By' and 'and', site cut from title", (f["authors"], f["title"], f["date"]) == ([["Smith", "Jane Q."], ["Lee", "Bob"]], "Bees are back", [2024, 3, 5]), f)
f = facts(ld=[{"@graph": [{"@type": "NewsArticle", "headline": "H", "datePublished": "March 5, 2024", "author": {"@id": "#p"}, "publisher": {"@type": "Organization", "name": "Pub"}},
                          {"@id": "#p", "@type": "Person", "name": "Ludwig van Beethoven"}]}])
check("JSON-LD graph with a reference", (f["authors"], f["site"], f["date"], f["title"]) == ([["van Beethoven", "Ludwig"]], "Pub", [2024, 3, 5], "H"), f)
f = facts(ld=[{"@type": "Article", "author": [{"@type": "Organization", "name": "Mayo Clinic"}]}], title="T")
check("JSON-LD organisation kept whole", f["authors"] == [["Mayo Clinic", ""]], f)
f = facts({"article:author": ["https://facebook.com/someone"]}, ld=[{"broken": 1}], title="Just a title", url=U + "?utm_source=x&id=3&fbclid=abc")
check("a link is not an author; nothing invented; tracking cut", (f["authors"], f["site"], f["date"], f["url"]) == ([], "", None, U + "?id=3"), f)
f = pf({"meta": {}, "ld": ["{not json"], "title": "", "url": U})
check("empty page", f["title"] == "" and f["authors"] == [], f)
f = facts({"author": ["Doe, Jane"]}); check("'Last, First' is one person", f["authors"] == [["Doe", "Jane"]], f["authors"])
f = facts({"author": ["Jane Doe, John Roe"]}); check("two full names split at the comma", f["authors"] == [["Doe", "Jane"], ["Roe", "John"]], f["authors"])
f = facts({"author": ["Department of Health and Human Services"]}); check("an agency with 'and' is one", f["authors"] == [["Department of Health and Human Services", ""]], f["authors"])
for t, want in (("2024-13-01", None), ("yesterday", None), ("5 March 2024", [2024, 3, 5]), ("20240305", [2024, 3, 5]), ("2024", [2024, 0, 0])):
    check("date " + t, ns["web_date"](t) == want, ns["web_date"](t))
C, W, X = ns["CITE_WORDS"], ns["WORKS_WORDS"], ns["NO_SOURCES_WORDS"]
for t, st in (("cite this", None), ("cite this page", None), ("cite this in apa", "apa"), ("cite this in mla", "mla"), ("citation for this page", None), ("cite this page in apa format", "apa")):
    m = C.fullmatch(t); check(t, m and m["style"] == st)
for t in ("works cited", "give me my works cited", "my sources", "paste my sources"): check(t, W.fullmatch(t))
check("clear my sources", X.fullmatch("clear my sources"))
for t in ("cite your sources", "what are good sources for bees", "site down", "cite this quote for me in my essay", "open my sources folder", "clear my notes", "sources of the nile"):
    check("left alone: " + t, not (C.fullmatch(t) or W.fullmatch(t) or X.fullmatch(t)))
print("%d/%d END" % (sum(ok), len(ok)))
