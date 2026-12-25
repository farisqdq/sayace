// node live_knock.js TIMES : how long until the helper on a PC sees a phone at the door, on the live relay. No Ace needed:
// the real page knocks for a room made for this test, and this asks every 8 s, as the helper does.
const { chromium } = require("playwright"), crypto = require("crypto"), { execFile } = require("child_process");
const times = +process.argv[2] || 4, SITE = process.env.SITE || "https://my.sayace.app";
const look = room => new Promise(done => execFile("curl", ["-s", "-m", "12", `${SITE}/api/ws?look=${room}`], (e, out) => { try { done(JSON.parse(out).knock.includes(room)); } catch (x) { done(null); } }));
(async () => { const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined });
  const one = async () => { const key = crypto.randomBytes(32), c = await b.newContext({ ignoreHTTPSErrors: true }), p = await c.newPage(); await p.goto(SITE + "/");
    for (let n = 0; n < 40 && !(await p.evaluate(() => typeof keysFrom === "function" && typeof Link === "function")); n++) { if (n % 10 === 9) await p.reload(); await p.waitForTimeout(300); }
    const start = Math.random() * 8000; const room = await p.evaluate(async raw => { const keys = await keysFrom(new Uint8Array(raw)); window.L = new Link(keys, { up() {}, down() {}, note() {} }); return keys.room; }, [...key]);
    const t0 = Date.now(), seen = []; await new Promise(r => setTimeout(r, start));
    while (Date.now() - t0 < 45000) { seen.push(await look(room)); if (seen.at(-1)) break; await new Promise(r => setTimeout(r, 8000)); }
    await c.close(); return { ok: !!seen.at(-1), after: Date.now() - t0, looks: seen.length }; };
  const all = await Promise.all(Array.from({ length: times }, one)); await b.close();
  for (const r of all) console.log(r.ok ? "PASS" : "FAIL", `seen after ${Math.round(r.after / 100) / 10} s, look ${r.looks}`); })();
