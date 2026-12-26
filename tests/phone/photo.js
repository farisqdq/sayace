// node photo.js PREFIX DISPLAY WINFOLDER : a photo picked on the real page has to show in the chat of the real app, whatever the link does
const { chromium, devices } = require("playwright"), fs = require("fs"), path = require("path"), os = require("os"), { spawn } = require("child_process");
const [prefix, display, win] = process.argv.slice(2), PORT = process.env.PORT || "8811", D = fs.mkdtempSync(path.join(os.tmpdir(), "photo-")), Z = p => "Z:" + p.replace(/\//g, "\\");
let good = 0, all = 0, relay = null, step = 0; const check = (n, ok, x = "") => { all++; good += !!ok; console.log((ok ? "PASS " : "FAIL ") + n, ok ? "" : JSON.stringify(x)); };
const nap = ms => new Promise(r => setTimeout(r, ms)), up = () => { relay = spawn("node", [__dirname + "/link/copies.js"], { env: { ...process.env, PORT, COPIES: "1" }, stdio: "ignore" }); }, down = async () => { relay.kill("SIGTERM"); await nap(300); };
const wait = async (f, s = 60) => { for (let i = 0; i < s * 10; i++) { if (fs.existsSync(path.join(D, "s_error"))) throw new Error(fs.readFileSync(path.join(D, "s_error"), "utf8")); if (fs.existsSync(path.join(D, f))) return JSON.parse(fs.readFileSync(path.join(D, f))); await nap(100); } throw new Error("no " + f); };
const pcNow = async () => { step++; fs.writeFileSync(path.join(D, "p_" + step), "1"); return wait("s_" + step, 20); };
(async () => {
  up(); const env = { ...process.env, PORT, T_DIR: Z(D), APP: Z(process.env.APPFILE || path.resolve(__dirname, "../../screen_answer.pyw")), WINEDEBUG: "-all", WINEPREFIX: prefix, GEMINI_API_KEY: "dummy" }; delete env.TMPDIR;
  spawn("bash", ["-c", 'timeout 200 xvfb-run -n "$1" -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe "$2" 2>&1 </dev/null | timeout 201 cat > "$3"', "-", display, Z(__dirname + "/photo.py"), path.join(D, "app.log")], { cwd: win, env, stdio: "ignore" });   // (Python for Windows will not start with a file as its output)
  const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"], defaultBrowserType: undefined }), p = await c.newPage(), errs = []; p.on("pageerror", e => errs.push(e.message));
  const states = () => p.evaluate(() => [...document.querySelectorAll("#log .sent")].map(x => x.textContent)), last = async (t, s = 30) => { for (let i = 0; i < s * 10; i++) { if ((await states()).pop()?.startsWith(t)) return true; await nap(100); } return false; };
  const noisy = async (w, h, colour) => Buffer.from((await p.evaluate(([w, h, colour]) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"), d = g.createImageData(w, h); for (let i = 0; i < d.data.length; i += 4) { const n = Math.random() * 120; d.data[i] = colour[0] + n; d.data[i + 1] = colour[1] + n; d.data[i + 2] = colour[2] + n; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); return c.toDataURL("image/jpeg", 0.9); }, [w, h, colour])).split(",")[1], "base64");
  const pick = buffer => p.setInputFiles("#pick", { name: "p.jpg", mimeType: "image/jpeg", buffer });
  try {
    await p.goto(await wait("s_code", 90)); await p.fill("#pin", "482915"); if (await p.isVisible("#pin2")) await p.fill("#pin2", "482915"); await p.click("#gateGo"); await p.waitForSelector("#link.on", { timeout: 40000 }); await nap(1200); if (await p.isVisible("#homeDone")) await p.click("#homeDone");
    const [one, two, three] = [await noisy(600, 800, [20, 60, 130]), await noisy(1700, 1300, [130, 40, 20]), await noisy(900, 600, [20, 130, 60])];
    await pick(one); check("the phone says it is on the PC", await last("On your PC"), await states());
    let s = await pcNow(); check("it is in the chat on the PC, as a picture", s.photos === 1 && s.drawn === 1 && s.clicks === 1 && s.open, s); check("and kept as a file", s.files.length === 1 && s.files[0] > 20000, s);
    await p.fill("#text", "what is this?"); await p.click("#write button.go"); await nap(2500); s = await pcNow(); check("a question about it lands under it", s.you.join("|") === "Photo from your phone|what is this?" && s.text.includes("cat"), s);
    // the camera puts the page to sleep: the link is down at the moment the photo is picked
    await down(); await p.waitForFunction(() => !inside, null, { timeout: 40000 }); await pick(three); check("no link: it says that it waits", await last("Waiting for your PC", 8), await states());
    up(); check("the link is back: it goes by itself", await last("On your PC", 60), await states()); s = await pcNow(); check("and it is in the chat", s.photos === 2 && s.drawn === 2 && s.files.length === 2, s);
    // cut in the middle of a large one
    await p.evaluate(() => { const real = link.send.bind(link); let n = 0; link.send = (k, ...a) => { if (k === 80 && ++n > 4 && !window.CUT) { window.CUT = 1; link.ws.close(); } return real(k, ...a); }; });
    await pick(two); check("cut half way: it still arrives", await last("On your PC", 60), await states()); await nap(1500); s = await pcNow(); check("once", s.photos === 3 && s.files.length === 3 && await p.evaluate(() => window.CUT === 1), s);
    // the PC already has it, and only its answer was lost
    await p.evaluate(async () => { const id = crypto.randomUUID(), c = document.createElement("canvas"); c.width = c.height = 300; c.getContext("2d").fillRect(0, 0, 300, 300); const bytes = new Uint8Array(await (await new Promise(r => c.toBlob(r, "image/jpeg"))).arrayBuffer()); window.OK = 0; const real = photoThere; for (let i = 0; i < 2; i++) { link.note({ t: "photo", id }); link.send(80, join([1], bytes)); await new Promise(r => setTimeout(r, 900)); } });
    s = await pcNow(); check("sent twice: shown once", s.photos === 4 && s.files.length === 4, s);
    await p.evaluate(() => { link.note({ t: "photo", id: "bad" }); link.send(80, join([1], new Uint8Array(5000))); }); await nap(800); s = await pcNow(); check("something that is no photo is not shown", s.photos === 4, s);
    fs.writeFileSync(path.join(D, "p_end"), "1"); const gone = await wait("s_gone", 20); check("deleted from the disk: the chat says so", gone.includes("moved or deleted"), gone);
    await p.screenshot({ path: path.join(D, "phone.png") }); check("no errors on the page", !errs.length, errs);
  } catch (e) { check("the run", false, String(e.stack || e).slice(0, 900)); }
  console.log(`${good}/${all} END   ${D}`); await b.close(); relay.kill(); fs.writeFileSync(path.join(D, "p_end"), "1"); await nap(2500); process.exit();
})();
