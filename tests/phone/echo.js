// Ace on a phone's loudspeaker: its voice goes out, and comes back into the microphone at different loudness, as on phones
// with good, poor and no echo cancelling. node echo.js ACE.wav PERSON.wav   (16-bit mono wav files)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), http = require("http");
const pcm = f => { const b = fs.readFileSync(f), at = b.indexOf("data") + 8; return { rate: b.readUInt32LE(24), data: [...new Int16Array(b.buffer.slice(b.byteOffset + at, b.byteOffset + at + ((b.length - at) & ~1)))] }; };
const [ace, person] = process.argv.slice(2, 4).map(pcm), T = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };
(async () => {
  const P = process.env.PAGE || path.join(__dirname, "../../portal/public"), web = http.createServer((q, r) => { const f = path.join(P, q.url === "/" ? "index.html" : q.url.split("?")[0]); try { r.setHeader("content-type", T[path.extname(f)] || "text/plain"); r.end(fs.readFileSync(f)); } catch (e) { r.statusCode = 404; r.end(); } }).listen(0); await new Promise(r => web.on("listening", r));
  const b = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] }); let good = 0, all = 0; const check = (n, ok, x) => { all++; good += !!ok; console.log((ok ? "PASS " : "FAIL ") + n, ok ? "" : JSON.stringify(x)); };
  const run = async (name, echo, scene) => {
    const p = await b.newPage(); await p.goto(`http://localhost:${web.address().port}/`);
    const r = await p.evaluate(async ([ace, person, echo, scene]) => {
      const pause = ms => new Promise(r => setTimeout(r, ms)), notes = [], shipped = []; link = { note: n => notes.push([Math.round(performance.now()), n]), send: (k, d) => { if (k === 65) shipped.push([Math.round(performance.now()), d.length / 32000, d[0]]); }, closed: false }; inside = pc.was = true; pc.quick = pc.voice = true; prefs.aloud = true;
      const ctx = unlock(); await ctx.resume(); const mic = ctx.createMediaStreamDestination(), room = ctx.createGain(), late = ctx.createDelay(1); room.gain.value = echo; late.delayTime.value = 0.13; room.connect(late); late.connect(mic);
      const hiss = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), h = hiss.getChannelData(0); for (let i = 0; i < h.length; i++) h[i] = (Math.random() - 0.5) * 0.003; const hs = ctx.createBufferSource(); hs.buffer = hiss; hs.loop = true; hs.connect(mic); hs.start();
      const real = AudioNode.prototype.connect; AudioNode.prototype.connect = function (to, ...x) { if (to === ctx.destination && this instanceof AudioBufferSourceNode) real.call(this, room); return real.call(this, to, ...x); };
      navigator.mediaDevices.getUserMedia = async () => mic.stream; await dial(); await pause(700);
      const loud = Math.sqrt(person.data.reduce((n, v) => n + v * v, 0) / person.data.length) / 32768;
      const talk = () => { const f = ctx.createBuffer(1, person.data.length, person.rate), d = f.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = person.data[i] / 32768 * 0.09 / loud; const s = ctx.createBufferSource(); s.buffer = f; real.call(s, mic); s.start(); return f.duration; };
      const reply = (turn, secs) => { const n = Math.floor(ace.rate * secs); for (let at = 0, k = 0; at < n; at += 44000, k++) { const c = Math.min(44000, n - at), o = new Uint8Array(4 + c * 2), v = new DataView(o.buffer); o[1] = turn; o[2] = ace.rate >> 8; o[3] = ace.rate & 255; for (let i = 0; i < c; i++) v.setInt16(4 + i * 2, ace.data[(at + i) % ace.data.length], true); play(o); } play(new Uint8Array([1, turn, ace.rate >> 8, ace.rate & 255])); };
      const out = {}, t0 = Math.round(performance.now()), states = new Set(), eye = setInterval(() => states.add($("callState").textContent), 100); let spoke = 0;
      if (scene === "alone") { reply(1, 7); await pause(9200); }
      if (scene === "over") { reply(1, 14); await pause(3000); out.said = performance.now(); spoke = talk(); await pause(200); while (talking() && performance.now() - out.said < 6000) await pause(20); out.stopped = Math.round(performance.now() - out.said); await pause(Math.max(0, spoke * 1000 - (performance.now() - out.said)) + 1600); }
      if (scene === "during") { spoke = talk(); out.said = performance.now(); await pause(spoke * 450); reply(1, 3); const end = out.said + spoke * 1000; out.on = 0; while (performance.now() < end) { if (sound.playing.size) out.on++; await pause(20); } out.began = 0; for (let i = 0; i < 300 && !sound.playing.size; i++) await pause(20); out.began = Math.round(performance.now() - end); await pause(4300); }
      if (scene === "after") { reply(1, 3); await pause(500); while (talking()) await pause(10); spoke = talk(); await pause(spoke * 1000 + 1500); }
      clearInterval(eye); out.states = [...states]; out.spoke = spoke; out.shipped = shipped.map(s => [s[0] - t0, +s[1].toFixed(2)]); out.sum = shipped.reduce((n, s) => n + s[1], 0); out.hush = notes.filter(n => n[1].t === "hush").length; out.hear = notes.filter(n => n[1].t === "hear" && n[1].on).length; out.echo = +call.echo.toFixed(2); return out;
    }, [ace, person, echo, scene]); await p.close(); return [name, r];
  };
  const names = { 0.03: "good echo cancelling", 0.2: "poor echo cancelling", 0.6: "none, quiet speaker", 1.1: "none, loud speaker" };
  const jobs = await Promise.all([0.03, 0.2, 0.6, 1.1].flatMap(e => [run("alone", e, "alone"), run("during", e, "during")]).concat([0.03, 0.2].map(e => run("over", e, "over")), [0.03, 0.6, 1.1].map(e => run("after", e, "after"))).map((j, i) => j.then(x => [i, ...x])));
  const E = [0.03, 0.03, 0.2, 0.2, 0.6, 0.6, 1.1, 1.1, 0.03, 0.2, 0.03, 0.6, 1.1];
  for (const [i, scene, r] of jobs) { const w = `(${names[E[i]]})`;
    if (scene === "alone") { check(`Ace talking for 7 s is never taken for you ${w}`, r.shipped.length === 0 && r.hush === 0 && r.hear === 0, r); check(`   and it says Speaking, then Listening ${w}`, r.states.includes("Speaking") && r.states.includes("Listening") && !r.states.includes("Hearing you"), r.states); }
    if (scene === "during") check(`a reply that comes while you talk waits, and all you said gets through ${w}`, r.on === 0 && r.sum > r.spoke - 0.35 && r.began >= 0 && r.hush === 0, r);
    if (scene === "over") check(`talking over it stops it in ${r.stopped} ms, and what you say gets through ${w}`, r.stopped < 1500 && r.hush === 1 && r.sum > r.spoke - 1.2, r);
    if (scene === "after") check(`answering straight after it is heard whole ${w}`, r.sum > r.spoke - 0.6 && r.hush === 0, r); }
  console.log(`${good}/${all}`); await b.close(); web.close();
})();
