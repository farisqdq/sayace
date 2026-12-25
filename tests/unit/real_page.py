"""Run the page-reading script in a real Chrome and format what comes back."""
import os, sys, json, subprocess, time, urllib.request, tempfile, base64, socket, struct, html
sys.path.insert(0, os.path.dirname(__file__))
from load import load
ns = load(["CITE_SCRIPT", "MONTH_NAMES", "MLA_MONTHS", "GROUP_WORDS", "web_date", "person_name", "author_names", "page_facts",
           "day_words", "stopped", "cite_authors", "cite_mla", "cite_apa"], {"html": html})
# Chrome cannot be driven without a websocket library, so the script's result is written into the page and dumped.
page = open(os.path.join(os.path.dirname(__file__), "page.html")).read()
probe = page.replace("<body>x", "<body><pre id=o></pre><script>document.getElementById('o').textContent=btoa(unescape(encodeURIComponent(" + ns["CITE_SCRIPT"] + ")))</script>")
d = tempfile.mkdtemp(); path = os.path.join(d, "p.html"); open(path, "w").write(probe)
out = subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--dump-dom", "file://" + path], capture_output=True, text=True, timeout=60).stdout
found = json.loads(base64.b64decode(out.split('<pre id="o">')[1].split("</pre>")[0]))
source = ns["page_facts"](found); source["accessed"] = [2026, 12, 25]
print(source); print(ns["cite_mla"](source))
good = source["title"] == "Bees & Trees" and source["authors"] == [["Smith", "Jane"], ["Lee", "Bob"]] and source["site"] == "The Daily Bee" and source["date"] == [2024, 3, 5]
print(("PASS" if good else "FAIL") + " read from a real page in Chrome")
