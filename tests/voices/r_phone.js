// WIN=the Wine test folder [OLD_ROOT=a checkout of an older release] node r_phone.js DISPLAY MODE : the real page linked to the real app
// under Wine (/root/wp2). MODE: new, oldpage (the older page) or oldpc (the older app).
const { chromium, devices } = require("playwright"), fs = require("fs"), path = require("path"), os = require("os"), { spawn } = require("child_process");
const [display, mode = "new"] = process.argv.slice(2), PORT = "8821", D = fs.mkdtempSync(path.join(os.tmpdir(), "r_phone-")), Z = p => "Z:" + p.replace(/\//g, "\\");
const REPO = path.join(__dirname, "../.."), OLD = process.env.OLD_ROOT || REPO, WIN = process.env.WIN, SAVED = "/root/wp2/drive_c/users/root/AppData/Roaming/ScreenAnswer/", SHOTS = process.env.SHOTS || D;
let good = 0, all = 0; const check = (n, ok, x = "") => { all++; good += !!ok; console.log((ok ? "PASS " : "FAIL ") + n, ok ? "" : JSON.stringify(x)); };
const nap = ms => new Promise(r => setTimeout(r, ms));
const read = f => { try { return JSON.parse(fs.readFileSync(path.join(D, f))); } catch (e) { return null; } };
const wait = async (f, s = 30) => { for (let i = 0; i < s * 10; i++) { if (fs.existsSync(path.join(D, "s_error"))) throw new Error(fs.readFileSync(path.join(D, "s_error"), "utf8")); const v = await f(); if (v) return v; await nap(100); } return null; };
const pcIs = (test, s = 12) => wait(() => { const v = read("s_state"); return v && test(v) ? v : null; }, s);
(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  const relay = spawn("node", [REPO + "/tests/phone/link/copies.js"], { env: { ...process.env, ROOT: mode === "oldpage" ? OLD : REPO, PORT, COPIES: "1" }, stdio: "inherit" });
  const env = { ...process.env, PORT, T_DIR: Z(D), APP: Z(mode === "oldpc" ? OLD + "/screen_answer.pyw" : REPO + "/screen_answer.pyw"), GEMINI_API_KEY: "dummy" }; delete env.TMPDIR;
  fs.copyFileSync(__dirname + "/r_phone.py", WIN + "/r_phone.py");
  const pcRun = spawn("bash", ["gate.sh", "wp2", display, "r_phone.py", "0", "r_phone", "100"], { cwd: WIN, env, stdio: "ignore" });
  const b = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
  const c = await b.newContext({ ...devices["iPhone 13"], defaultBrowserType: undefined }), p = await c.newPage(), errs = []; p.on("pageerror", e => errs.push(e.message)); p.on("console", m => { if (m.type() === "error") errs.push(m.text()); });
  await p.addInitScript(() => {   // a microphone that is quiet until fakeSay() plays a recording into it
    let ctx, out;
    const ready = () => { if (!ctx) { ctx = new AudioContext(); out = ctx.createMediaStreamDestination(); } ctx.resume(); };
    navigator.mediaDevices.getUserMedia = async () => { ready(); return out.stream; };
    window.fakeSay = async b64 => { ready(); const audio = await ctx.decodeAudioData(Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer), s = ctx.createBufferSource(); s.buffer = audio; s.connect(out); s.start(); return audio.duration; };
  });
  const say = async name => { const long = await p.evaluate(x => fakeSay(x), fs.readFileSync(SAVED + name).toString("base64")); await nap(long * 1000 - 300); };
  const log = () => p.evaluate(() => [...document.querySelectorAll("#log p")].map(x => x.textContent));
  const logHas = (re, s = 12) => wait(async () => (await log()).some(t => re.test(t)), s);
  try {
    const code = await wait(() => read("s_code"), 450); if (!code) throw new Error("the PC never started");
    await p.goto(code); await p.fill("#pin", "482915"); if (await p.isVisible("#pin2")) await p.fill("#pin2", "482915"); await p.click("#gateGo");
    await p.waitForSelector("#link.on", { timeout: 40000 }); await nap(1000); if (await p.isVisible("#homeDone")) await p.click("#homeDone");
    await p.click("#gear");
    if (mode === "oldpc") {
      check("older PC: the voice, speed, language and model rows stay hidden", !(await p.isVisible("#setVoice")) && !(await p.isVisible("#setModel")));
      check("older PC: hold to talk is there all the same", await p.isVisible("#hold")); await p.click("#done");
      await p.fill("#text", "what is the capital of France"); await p.click("#write button.go"); check("older PC: typing still works", await logHas(/Answer to what is the capital/), await log());
    } else if (mode === "oldpage") {
      check("older page: no new rows, options open as before", await p.isVisible("#aloud") && !(await p.$("#setVoice"))); await p.click("#done");
      await p.fill("#text", "what is the capital of France"); await p.click("#write button.go"); check("older page with the new PC: typing works", await logHas(/Answer to what is the capital/), await log());
    } else {
      await p.waitForSelector("#setVoice", { state: "visible" });
      const rows = await p.evaluate(() => ["setVoice", "setSpeed", "setLanguage", "setModel"].map(i => [$(i).options.length, $(i).value]));
      check("the options show what there is and what is chosen", JSON.stringify(rows) === JSON.stringify([[7, "alan"], [4, "fast"], [43, "en"], [3, "haiku"]]), rows);
      await p.screenshot({ path: SHOTS + "/iphone_options.png" });
      await p.selectOption("#setVoice", "jenny_dioco"); check("voice set from the phone", await pcIs(s => s.voice === "jenny_dioco"), read("s_state")); check("and it says what happened", await logHas(/how I sound now/), await log());
      await p.selectOption("#setVoice", "amy"); check("a voice that cannot be fetched: says so, nothing changes", await logHas(/Nothing has changed/) && read("s_state").voice === "jenny_dioco", await log());
      check("the select goes back to the voice in use", await wait(async () => await p.inputValue("#setVoice") === "jenny_dioco", 5));
      await p.selectOption("#setSpeed", "slow"); check("speed set from the phone", await pcIs(s => s.speed === "slow") && await logHas(/Speed: slow/), read("s_state"));
      await p.selectOption("#setModel", "opus"); check("model set goes through the command 'use opus'", await pcIs(s => s.model === "opus" && s.asked_models.length === 1) && await logHas(/Opus from here on/), read("s_state"));
      await p.selectOption("#setLanguage", "es"); check("language set from the phone", await pcIs(s => s.language === "es") && await logHas(/Ahora hablo español/), [read("s_state"), await log()]);
      await p.click("#hold"); await p.click("#done");
      await p.click("#talk"); await p.waitForSelector("#holdBtn", { state: "visible" }); await nap(600);
      const state = () => p.textContent("#callState");
      check("in a call the state says Hold to talk, and Mute is gone", await wait(async () => await state() === "Hold to talk", 10) && !(await p.isVisible("#mute")), await state());
      const size = await p.evaluate(() => { const r = $("holdBtn").getBoundingClientRect(), s = getComputedStyle($("holdBtn")); return [r.width, r.height, s.userSelect || s.webkitUserSelect]; });
      check("the button is big enough for a thumb and does not select", size[0] > 200 && size[1] >= 80 && size[2] === "none", size);
      await p.screenshot({ path: SHOTS + "/iphone_call.png" });
      const hold = async () => { const r = await (await p.$("#holdBtn")).boundingBox(); await p.mouse.move(r.x + r.width / 2, r.y + r.height / 2); await p.mouse.down(); };
      const before = read("s_state").you.length; await say("t_en.wav"); await nap(1800);
      check("not held: what the microphone picks up goes nowhere", read("s_state").you.length === before, read("s_state").you);
      await hold(); await nap(250); check("held: Listening", await state() === "Listening", await state()); await p.screenshot({ path: SHOTS + "/iphone_holding.png" });
      await say("t_es0.wav"); await nap(500); let t = Date.now(); await p.mouse.up();
      check("let go: Thinking", await wait(async () => (await state()) === "Thinking", 3), await state());
      let s = await pcIs(v => v.you.some(x => /tiempo/i.test(x)), 20); console.log("   Spanish, release to words on the PC: " + ((Date.now() - t) / 1000).toFixed(1) + "s");
      check("Spanish over the phone, by the many-language model", s && s.many, read("s_state"));
      await p.click("#gear"); await p.selectOption("#setLanguage", "en"); await p.click("#done"); check("back to English", await pcIs(x => x.language === "en"), read("s_state"));
      await hold(); await say("t_en.wav"); await nap(100); t = Date.now(); await p.mouse.up();
      s = await pcIs(v => v.you.some(x => /time/i.test(x)), 20); console.log("   English, release to words on the PC: " + ((Date.now() - t) / 1000).toFixed(1) + "s");
      check("English over the phone", !!s, read("s_state"));
      const n = read("s_state").you.length;
      await p.evaluate(() => document.activeElement.blur()); await p.keyboard.down("Space"); await nap(200); check("the space bar holds it", await state() === "Listening", await state());
      await say("t_en.wav"); await p.keyboard.up("Space"); check("and letting go sends", await pcIs(v => v.you.length > n, 20), read("s_state").you);
      await hold(); await p.evaluate(() => $("holdBtn").dispatchEvent(new PointerEvent("pointercancel", { pointerId: 1 }))); check("pointercancel lets go", await p.evaluate(() => !call.holding)); await p.mouse.up();
      await hold(); await p.evaluate(() => { Object.defineProperty(document, "hidden", { configurable: true, get: () => true }); document.dispatchEvent(new Event("visibilitychange")); }); check("the page going to the background lets go", await p.evaluate(() => !call.holding)); await p.evaluate(() => { delete document.hidden; }); await p.mouse.up();
      await p.setViewportSize({ width: 1280, height: 800 }); await nap(700); await p.screenshot({ path: SHOTS + "/wide_call.png" });
      await p.click("#gear"); await nap(300); await p.screenshot({ path: SHOTS + "/wide_options.png" });
      await p.click("#hold"); await p.click("#done"); check("hold off again in a call: Mute is back, the button gone", await p.isVisible("#mute") && !(await p.isVisible("#holdBtn")));
      await p.click("#hang"); check("remembered on the phone", await p.evaluate(() => JSON.parse(localStorage.prefs).hold === false));
    }
    check("no errors on the page", !errs.length, errs);
  } catch (e) { check("the run", false, String(e.stack || e).slice(0, 900)); }
  console.log(`${good}/${all} END (${mode})`); fs.writeFileSync(path.join(D, "p_end"), "1"); await b.close(); relay.kill(); await nap(2500); process.exit();
})();
