// Runs Ace's caption script on every page in the folder it is given, in the real Chromium. Writes out.json there.
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const dir = process.argv[2], script = JSON.parse(fs.readFileSync(path.join(dir, 'script.json')));
(async () => {
  const kinds = { '.html': 'text/html; charset=utf-8', '.vtt': 'text/vtt', '.webm': 'video/webm' };
  const server = http.createServer((q, r) => {
    const f = path.join(dir, path.basename(q.url.split('?')[0]));
    if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': kinds[path.extname(f)] || 'text/plain' }); r.end(fs.readFileSync(f));
  });
  await new Promise(ok => server.listen(0, '127.0.0.1', ok));
  const at = server.address().port, b = await chromium.launch(), out = {};
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html'))) {
    const name = f.slice(0, -5), p = await b.newPage();
    await p.route('https://www.youtube.com/**', r => { const f = path.join(dir, path.basename(new URL(r.request().url()).pathname));  // nothing goes to the real one
      return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: kinds[path.extname(f)] }) : r.abort(); });
    await p.goto(name.startsWith('yt_') ? `https://www.youtube.com/${f}` : `http://127.0.0.1:${at}/${f}`); await p.waitForTimeout(500);
    const t = Date.now(), read = await p.evaluate(script), ms = Date.now() - t;
    out[name] = { read, ms, shut: await p.evaluate('window.shut'), modes: await p.evaluate("[...(document.querySelector('video') || {textTracks: []}).textTracks].map(t => t.mode)") };
    await p.close();
  }
  fs.writeFileSync(path.join(dir, 'out.json'), JSON.stringify(out)); await b.close(); server.close();
})();
