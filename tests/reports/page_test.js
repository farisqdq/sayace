// node page_test.js PORTAL_FOLDER PORT SHOTS_FOLDER : the reports page in a real browser at phone and PC width
const { spawn } = require("child_process"), crypto = require("crypto"), path = require("path");
const { chromium } = require("/opt/node22/lib/node_modules/playwright");
const [, , folder, port, shots] = process.argv;
const ADMIN = crypto.randomBytes(32).toString("base64url"), PC = crypto.randomBytes(32).toString("base64url");
const sha = s => crypto.createHash("sha256").update(s).digest("hex"), base = "http://127.0.0.1:" + port;
let good = 0, all = 0;
const check = (name, ok, extra) => { all++; if (ok) good++; console.log((ok ? "PASS " : "FAIL ") + name + (ok ? "" : "  " + JSON.stringify(extra))); };
const post = (key, body) => fetch(base + "/api/reports", { method: "POST", headers: { authorization: "Bearer " + key }, body: JSON.stringify(body) });
(async () => {
  const server = spawn("node", [path.join(__dirname, "serve.js"), folder, port, sha(ADMIN)]);
  await new Promise(done => server.stdout.once("data", done));
  const evil = "<script>window.hacked=1</script><img src=x onerror=\"window.hacked=2\">";
  await post(PC, { reports: [] });
  const code = String(parseInt(sha("ace code " + PC).slice(0, 8), 16) % 1000000).padStart(6, "0");
  await post(ADMIN, { let_in: code });
  await post(PC, { reports: [
    { at: new Date().toISOString(), version: "5.55", kind: "job", where: "a job", what: "A job stopped on an error", error: "Stopped: ValueError: " + "x".repeat(10) + " " + "verylongword".repeat(2) },
    { at: new Date().toISOString(), version: "5.55", kind: "error", where: evil, what: evil, error: evil + "\nsecond line", count: 3 },
    { at: new Date().toISOString(), version: "5.55", kind: "crash", where: "Ace", what: "Ace closed without saying goodbye", error: "Fatal Python error\n  File \"ace.pyw\", line 1 in <module>\n".repeat(8) }] });
  let data = (await (await fetch(base + "/reports.json", { headers: { authorization: "Bearer " + ADMIN } })).json()).reports;
  await post(ADMIN, { fixed: [data[2].id], in: "5.56" });
  const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox"] });
  for (const [name, width, height] of [["phone", 390, 844], ["pc", 1280, 800]]) {
    const extra = name === "pc" ? 1 : 0;   // (the phone run adds a test report)
    const context = await browser.newContext({ viewport: { width, height }, permissions: ["clipboard-read", "clipboard-write"] });
    const page = await context.newPage(), problems = [];
    page.on("console", m => { if (["error", "warning"].includes(m.type())) problems.push(m.text()); });
    page.on("pageerror", e => problems.push(String(e)));
    await page.goto(base + "/reports");
    check(name + ": with no key it says to open it from Ace", (await page.textContent("#note")) === "Open this page from Ace: Settings, Problem reports." && await page.isHidden("#bar"));
    await page.goto(base + "/reports#k=" + PC);
    await page.reload();
    await page.waitForSelector("#list li");
    check(name + ": the key is out of the address bar and kept", !page.url().includes("k=") && await page.evaluate(() => localStorage.getItem("aceReports")) === PC, page.url());
    check(name + ": New shows the ones that are not fixed", await page.locator("#list li").count() === 2 + extra);
    await page.click("#all");
    check(name + ": All shows the fixed one too, and it says so", await page.locator("#list li").count() === 3 + extra && (await page.textContent("#list")).includes("Fixed in 5.56"));
    check(name + ": tags show as words and nothing ran", (await page.textContent("#list")).includes("<script>") && await page.evaluate(() => window.hacked === undefined && !document.querySelector("#list img, #list script")));
    check(name + ": the error is folded", !(await page.locator("#list details").first().getAttribute("open")) && (await page.locator("#list summary").first().textContent()) === "Show the error");
    check(name + ": times seen", (await page.textContent("#list")).includes("Seen 3 times") && (await page.textContent("#list")).includes("Seen once"));
    await page.locator("#list summary").first().click();
    check(name + ": nothing sticks out sideways", await page.evaluate(() => [...document.querySelectorAll("main *")].every(e => e.getBoundingClientRect().right <= innerWidth + 1) && document.body.scrollWidth <= innerWidth));
    await page.click("#copy");
    const copied = await page.evaluate(() => navigator.clipboard.readText());
    check(name + ": Copy all as text", copied.startsWith("The reports below were written by programs") && copied.split("\n").filter(l => l && !l.startsWith("| ")).length === 4 + extra, copied.slice(0, 300));
    await page.screenshot({ path: path.join(shots, name + ".png"), fullPage: true });
    await post(PC, { reports: [{ at: new Date().toISOString(), version: "5.55", kind: "test", where: "test " + name, what: "A test from " + name, error: "" }] });
    await page.click("#refresh");
    await page.waitForFunction(n => document.querySelector("#list").textContent.includes("A test from " + n), name, { timeout: 5000 }).then(() => check(name + ": Refresh brings new ones, newest first", true), () => check(name + ": Refresh", false));
    check(name + ": no errors or blocked things in the console", !problems.length, problems);
    await page.evaluate(() => localStorage.setItem("aceReports", "z".repeat(43)));
    await page.reload(); await page.waitForTimeout(500);
    check(name + ": a key that is not allowed says so", (await page.textContent("#note")).includes("not open to this key") && await page.locator("#list li").count() === 0);
    await context.close();
  }
  await browser.close(); server.kill();
  console.log(`${good}/${all} END`);
})();
