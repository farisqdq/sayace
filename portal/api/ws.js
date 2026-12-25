// The relay between a phone and a PC running Ace. It keeps nothing: two sockets that name the same room are
// joined, and what one sends is handed to the other. Everything passing through is encrypted by the two ends
// with a key that was only ever shown on the PC's own screen, so there is nothing here to read.
const http = require("http");
const { WebSocketServer } = require("ws");

const rooms = new Map();   // room -> { pc, phone }
const knocks = new Map();  // room -> when a phone last asked for its PC
const ROOM = /^[0-9a-f]{32}$/;
const LIFE = 280000;       // a function may run 300 s: both ends are asked to come back just before that

const server = http.createServer((req, res) => {
  const q = new URL(req.url, "http://x").searchParams, now = Date.now();
  res.setHeader("content-type", "application/json");
  res.setHeader("cache-control", "no-store");
  for (const [room, at] of knocks) if (now - at > 25000) knocks.delete(room);
  if (ROOM.test(q.get("knock") || "")) {
    if (knocks.size < 5000) knocks.set(q.get("knock"), now);
    return res.end("{}");
  }
  const looked = (q.get("look") || "").split(",").slice(0, 24).filter(r => ROOM.test(r) && knocks.has(r));
  res.end(JSON.stringify({ knock: looked }));
});

const wss = new WebSocketServer({ server, maxPayload: 256 * 1024, perMessageDeflate: false });
const tell = (ws, what) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(what)); };

wss.on("connection", (ws, req) => {
  const q = new URL(req.url, "http://x").searchParams, name = q.get("room") || "", me = q.get("as");
  if (!ROOM.test(name) || (me !== "pc" && me !== "phone") || (rooms.size >= 2000 && !rooms.has(name))) return ws.close(4003, "no");
  const other = me === "pc" ? "phone" : "pc";
  const room = rooms.get(name) || {};
  rooms.set(name, room);
  if (room[me]) room[me].close(4000, "replaced");
  room[me] = ws;
  if (me === "pc") knocks.delete(name);
  if (room[other]) { tell(ws, { peer: true }); tell(room[other], { peer: true }); }
  let allowed = 4e6, last = Date.now();   // bytes: 4 MB at once, then 1.5 MB a second
  ws.on("message", (data, binary) => {
    if (!binary) return;                   // only the ends' encrypted messages are passed on
    const now = Date.now();
    allowed = Math.min(4e6, allowed + (now - last) * 1500) - data.length;
    last = now;
    if (allowed < 0) return ws.close(4008, "too much");
    if (me === "phone") knocks.delete(name);   // it has its PC now
    const to = room[other];
    if (to && to.readyState === 1 && to.bufferedAmount < 2e6) to.send(data, { binary: true });
  });
  const renew = setTimeout(() => ws.close(4001, "renew"), LIFE);
  const alone = setInterval(() => { if (!room[other]) ws.close(4002, "alone"); }, 45000);
  const beat = setInterval(() => { try { ws.ping(); } catch (e) { /* closing */ } }, 20000);
  ws.on("error", () => {});
  ws.on("close", () => {
    clearTimeout(renew); clearInterval(alone); clearInterval(beat);
    if (room[me] !== ws) return;           // another took this place already
    delete room[me];
    tell(room[other], { peer: false });
    if (!room[other]) rooms.delete(name);
  });
});

module.exports = server;
if (require.main === module) server.listen(process.env.PORT || 8790);
