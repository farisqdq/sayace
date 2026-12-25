// Reviewer: the REAL phone page (portal/public/app.js) in Chrome. The user connects, types the PIN, and from then on touches nothing.
// node fr_page.js DIR PORT
const { chromium } = require("/opt/node-tools/node_modules/playwright");
const fs = require("fs");
const [D, PORT] = process.argv.slice(2);
const log = (...w) => fs.appendFileSync(D + "/page.log", (Date.now() / 1000).toFixed(2) + " " + w.join(" ") + "\n");
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  for (let i = 0; i < 300 && !fs.existsSync(D + "/go1"); i++) await sleep(300);
  const browser = await chromium.launch({ args: ["--no-proxy-server"] });
  const page = await browser.newPage();
  page.on("pageerror", e => log("page error", e.message));
  await page.goto(`http://127.0.0.1:${PORT}/`);
  const key = fs.readFileSync(D + "/key.txt", "utf8").trim();
  await page.evaluate(async hex => { const raw = Uint8Array.from(hex.match(/../g), h => parseInt(h, 16)); const k = await keysFrom(raw); await kept("readwrite", s => s.put({ ...k, name: "Test PC" }, "pc")); }, key);
  await page.reload();
  await page.waitForSelector("#gateForm:not([hidden])");
  await page.fill("#pin", "1234"); await page.click("#gateGo");
  log("typed the PIN; the user touches nothing from here on");
  page.on("request", r => { if (r.url().includes("?knock=")) log("knock"); });
  let last = "";
  for (let i = 0; i < 240; i++) {
    const now = await page.evaluate(() => `inside=${inside} typed=${typed} gate=${$("start").hidden ? "" : JSON.stringify($("gateText").textContent + " | " + $("gateNote").textContent)}`).catch(() => "?");
    if (now !== last) { log("page:", now); last = now; }
    await sleep(500);
  }
  await browser.close();
})().catch(e => { log("failed", e.stack); process.exit(1); });
