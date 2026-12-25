// node run.js SECONDS : the real page against the real PC code, through copies of the relay that do not know each other
const { chromium } = require("playwright"), { spawn } = require("child_process"), crypto = require("crypto");
const secs = +process.argv[2] || 40, PORT = process.env.PORT || "8801", key = crypto.randomBytes(32);
(async () => {
  const env = { ...process.env, PORT }, relay = spawn("node", [__dirname + "/copies.js"], { env, stdio: "ignore" }); await new Promise(r => setTimeout(r, 900));
  const pc = spawn("python3", [__dirname + "/pc.py", key.toString("hex"), String(secs)], { env }); let out = "", err = ""; pc.stdout.on("data", d => out += d); pc.stderr.on("data", d => err += d);
  const b = await chromium.launch(), p = await b.newPage(), errs = []; p.on("pageerror", e => errs.push(e.message)); await p.goto(`http://127.0.0.1:${PORT}/`);
  await p.evaluate(async ([raw, life]) => {
    window.R = { got: [], sent: 0, down: 0, met: 0, gaps: [], t0: performance.now() };
    const keys = await keysFrom(new Uint8Array(raw)); typed = true; pin = "1"; pc.was = true;
    link = new Link(keys, { up() { hello(); }, down() { R.down++; }, note(n) { if (n.t === "in") { link.admit(n.rel); if (!R.met) R.met = performance.now() - R.t0; if (R.since) { R.gaps.push(Math.round(performance.now() - R.since)); R.since = 0; } } else if (n.t === "say") R.got.push(n.text); } });
    const dial = link.dial.bind(link); link.dial = () => { dial(); if (link.next && life) link.next.life = life * (0.8 + Math.random() * 0.4); };
    const lost = link.lost.bind(link); link.lost = () => { if (link.ready && !R.since) R.since = performance.now(); lost(); };
    R.timer = setInterval(() => { R.sent++; if (R.sent % 5) link.note({ t: "text", text: "p" + R.sent }); else { const v = new Uint8Array(3000); new DataView(v.buffer).setUint32(0, R.sent); link.send(65, join([2], v)); } }, 60);
  }, [[...key], +process.env.PAGE_LIFE || 0]);
  await p.waitForTimeout(secs * 1000); await p.evaluate(() => clearInterval(R.timer)); await new Promise(r => pc.on("close", r));
  const page = await p.evaluate(() => ({ ...R, timer: 0, left: link.unacked.length })); await b.close(); relay.kill();
  const d = JSON.parse(out || "{}"); if (!out) console.log("PC:", err.slice(-600));
  const here = page.got.filter(t => t !== "last"), want = n => Array.from({ length: n }, (_, i) => i + 1);
  const toPhone = JSON.stringify(here.map(t => +t.slice(1))) === JSON.stringify(want(d.sent)), toPc = JSON.stringify(d.got.map(t => typeof t === "number" ? t : +t.slice(1))) === JSON.stringify(want(page.sent));
  const missP = want(d.sent).filter(n => !here.includes("n" + n)).length, dupP = here.length - new Set(here).size, all = d.got.map(t => typeof t === "number" ? t : +t.slice(1)), missC = want(page.sent).filter(n => !all.includes(n)).length, dupC = all.length - new Set(all).size;
  const g = page.gaps.sort((x, y) => x - y);
  console.log((toPhone && toPc && !errs.length ? "PASS" : "FAIL"), `first met after ${Math.round(page.met)} ms | re-met ${d.ups - 1} times, gaps ms median ${g[g.length >> 1]} worst ${g[g.length - 1]} | shown as "Reconnecting" ${page.down} times`);
  console.log(`   PC to phone: ${d.sent} sent, ${missP} missing, ${dupP} twice | phone to PC: ${page.sent} sent, ${missC} missing, ${dupC} twice | in order ${toPhone} ${toPc}`, errs.slice(0, 3).join(" ; "));
})();
