// node live.js SECONDS COUNT : the live page and the live relay against this PC code, with keys made for this test alone
const { chromium } = require("playwright"), { spawn } = require("child_process"), crypto = require("crypto");
const secs = +process.argv[2] || 20, times = +process.argv[3] || 1, SITE = process.env.SITE || "https://my.sayace.app";
(async () => { const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined }); const met = [];
  for (let k = 0; k < times; k++) { const key = crypto.randomBytes(32), c = await b.newContext({ ignoreHTTPSErrors: true }), p = await c.newPage(); await p.goto(SITE + "/");
    const pc = spawn("python3", [__dirname + "/pc.py", key.toString("hex"), String(secs)], { env: { ...process.env, SITE } }); let out = "", err = ""; pc.stdout.on("data", d => out += d); pc.stderr.on("data", d => err += d);
    await p.evaluate(async raw => { window.R = { got: 0, sent: 0, down: 0, met: 0, gaps: [], t0: performance.now(), rtt: [] }; typed = true; pin = "1"; pc.was = true;
      link = new Link(await keysFrom(new Uint8Array(raw)), { up() { hello(); }, down() { R.down++; }, note(n) { if (n.t === "in") { link.admit(n.rel); if (!R.met) R.met = performance.now() - R.t0; if (R.since) { R.gaps.push(Math.round(performance.now() - R.since)); R.since = 0; } } else if (n.t === "say") R.got++; } });
      const lost = link.lost.bind(link); link.lost = () => { if (link.ready && !R.since) R.since = performance.now(); lost(); }; R.timer = setInterval(() => { R.sent++; link.note({ t: "text", text: "p" + R.sent }); }, 200); }, [...key]);
    await p.waitForTimeout(secs * 1000); await p.evaluate(() => clearInterval(R.timer)); await new Promise(r => pc.on("close", r));
    const r = await p.evaluate(() => R), d = JSON.parse(out || "{}"); await c.close(); if (!out) console.log("PC:", err.slice(-400));
    const all = d.got || []; console.log(`${r.met && r.got === d.sent + 1 && all.length === r.sent ? "PASS" : "FAIL"} met after ${Math.round(r.met)} ms | PC to phone ${r.got}/${d.sent + 1}, phone to PC ${all.length}/${r.sent} | gaps ${JSON.stringify(r.gaps)} | "Reconnecting" ${r.down} times`); }
  await b.close(); })();
