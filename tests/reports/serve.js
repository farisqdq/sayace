// A local stand-in for the site: the function, the pages and vercel.json's rewrites and headers. For tests only.
// node serve.js PORTAL_FOLDER PORT ADMIN_SHA [state-file]   (POST /_test/... steers it)
const http = require("http"), fs = require("fs"), path = require("path");
const { store, faults } = require("./blobfake.js");
const [, , folder, port, adminSha] = process.argv;
process.env.REPORTS_ADMIN = adminSha;
const api = require(path.resolve(folder, "api/reports.js"));
const site = JSON.parse(fs.readFileSync(path.join(folder, "vercel.json"), "utf8"));
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".svg": "image/svg+xml" };
const log = [];
http.createServer((req, res) => {
  let url = new URL(req.url, "http://x");
  for (const h of site.headers[0].headers) res.setHeader(h.key, h.value);
  if (url.pathname.startsWith("/_test/")) {
    const what = url.pathname.slice(7);
    if (what === "state") return res.end(JSON.stringify({ blob: store.has("reports.json") ? JSON.parse(store.get("reports.json").body) : null, log, waiting: [...api.parts.waiting] }));
    if (what === "fail") faults.put = faults.get = new Error("storage is down");
    if (what === "ok") faults.put = faults.get = null;
    if (what === "reset") { store.clear(); api.parts.waiting.clear(); log.length = 0; faults.put = faults.get = null; }
    return res.end("{}");
  }
  const rule = site.rewrites.find(r => r.source === url.pathname);
  if (rule) url = new URL(rule.destination + (url.search ? (rule.destination.includes("?") ? "&" : "?") + url.search.slice(1) : ""), "http://x");
  if (url.pathname === "/api/reports") {
    req.url = url.pathname + url.search;
    res.on("finish", () => log.push({ method: req.method, status: res.statusCode, at: Date.now() }));
    return api(req, res);
  }
  const file = path.join(folder, "public", path.normalize(url.pathname));
  fs.readFile(file, (err, data) => {
    if (err) { res.statusCode = 404; return res.end("no"); }
    res.setHeader("content-type", types[path.extname(file)] || "application/octet-stream"); res.end(data);
  });
}).listen(Number(port), "127.0.0.1", () => console.log("listening " + port));
