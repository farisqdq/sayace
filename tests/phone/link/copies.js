// Several copies of the relay behind one door that picks one at random, as the host does. Now and then a line is cut.
const net = require("net"), http = require("http"), fs = require("fs"), path = require("path"), { fork } = require("child_process");
const R = process.env.ROOT || path.join(__dirname, "../../.."), PORT = +process.env.PORT || 8801, COPIES = +process.env.COPIES || 3;
if (process.argv[2]) {   // one copy: the relay, and the page
  const relay = require(R + "/portal/api/ws.js"), answer = relay.listeners("request")[0]; relay.removeAllListeners("request");
  const T = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".png": "image/png" };
  const csp = JSON.parse(fs.readFileSync(R + "/portal/vercel.json")).headers[0].headers; if (process.env.WIRE) relay.on("connection", s => s.on("data", d => fs.appendFileSync(process.env.WIRE, d)));
  relay.on("request", (q, r) => { for (const x of csp) r.setHeader(x.key, x.value.replace("wss:", "wss: ws:")); if (q.url.startsWith("/api/")) return answer(q, r); const f = path.join(R, "portal/public", q.url === "/" ? "index.html" : q.url.split("?")[0]); try { r.setHeader("content-type", T[path.extname(f)] || "text/plain"); r.end(fs.readFileSync(f)); } catch (e) { r.statusCode = 404; r.end(); } });
  relay.listen(+process.argv[2]);
} else {
  const kids = []; for (let i = 1; i <= COPIES; i++) kids.push(fork(__filename, [String(PORT + i)], { stdio: "ignore" }));
  process.on("SIGTERM", () => { kids.forEach(k => k.kill()); process.exit(); });
  const live = new Set(), cut = +process.env.CUT || 0; let cuts = 0;
  net.createServer(a => { const b = net.connect(PORT + 1 + Math.floor(Math.random() * COPIES), "127.0.0.1"); live.add(a); const end = () => { live.delete(a); a.destroy(); b.destroy(); }; a.pipe(b); b.pipe(a); a.on("error", end); b.on("error", end); a.on("close", end); b.on("close", end); }).listen(PORT);
  if (cut) setInterval(() => { const all = [...live]; if (all.length) { all[Math.floor(Math.random() * all.length)].destroy(); cuts++; } }, cut);
}
