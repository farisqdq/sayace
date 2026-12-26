// The two page scripts of Ace, run in the real Chromium on every layout. Writes out.json.
const {chromium} = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const here = __dirname, S = require(path.join(here, 'scripts.json'));
(async () => {
  const server = http.createServer((q, r) => { const f = path.join(here, q.url.split('?')[0].slice(1) + '.html');
    if (!fs.existsSync(f)) { r.writeHead(404); return r.end('<title>Not found</title>gone'); }
    r.writeHead(200, {'content-type': 'text/html; charset=utf-8'}); r.end(fs.readFileSync(f)); });
  await new Promise(ok => server.listen(8476, '127.0.0.1', ok));
  const b = await chromium.launch({executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox']});
  const p = await b.newPage(), out = {};
  for (const f of fs.readdirSync(here).filter(f => f.endsWith('.html'))) {
    const name = f.slice(0, -5); await p.goto('http://127.0.0.1:8476/' + name);
    let t = Date.now(); const art = await p.evaluate(S.ARTICLE_SCRIPT); const ms = Date.now() - t;
    out[name] = {article: art, words: (await p.evaluate(S.PAGE_WORDS_SCRIPT))[1], watch: await p.evaluate(S.WATCH_PAGE_SCRIPT), ms};
  }
  fs.writeFileSync(path.join(here, 'out.json'), JSON.stringify(out));
  await b.close(); server.close();
})();
