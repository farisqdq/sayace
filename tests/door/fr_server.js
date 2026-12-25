// Reviewer: the real phone page and the real relay on one port. node fr_server.js PORT
const http = require("http"), fs = require("fs"), path = require("path");
const relay = require("/home/user/sayace/portal/api/ws.js");
const PUB = "/home/user/sayace/portal/public";
const types = { ".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml", ".png": "image/png" };
const server = http.createServer((req, res) => {
  const p = new URL(req.url, "http://x").pathname;
  if (p === "/api/ws") return relay.emit("request", req, res);
  const file = path.join(PUB, p === "/" ? "index.html" : p);
  fs.readFile(file, (e, data) => { if (e) { res.statusCode = 404; return res.end(); } res.setHeader("content-type", types[path.extname(file)] || "application/octet-stream"); res.end(data); });
});
server.on("upgrade", (r, s, h) => relay.emit("upgrade", r, s, h));
server.listen(+process.argv[2]);
