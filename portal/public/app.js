"use strict";
// Ace on the phone. Everything to and from the PC is encrypted here and on the PC; the relay in between only
// passes it on. The key arrives once, in the code scanned off the PC's screen (after the #, which browsers never
// send to a server), and is then kept in a form this page can use but not read out again.
const $ = id => document.getElementById(id), enc = new TextEncoder(), dec = new TextDecoder();
const show = (id, on = true) => { $(id).hidden = !on; if (id === "asking" && !$("desk").hidden) place(); };

// ---- keys
const b64 = text => Uint8Array.from(atob(text.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));
const join = (...parts) => { const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let at = 0; for (const p of parts) { out.set(p, at); at += p.length; } return out; };
const hkdf = (info, salt = new Uint8Array(0)) => ({ name: "HKDF", hash: "SHA-256", salt, info: enc.encode(info) });
async function keysFrom(raw) {
  const main = await crypto.subtle.importKey("raw", raw, "HKDF", false, ["deriveBits", "deriveKey"]);
  const room = [...new Uint8Array(await crypto.subtle.deriveBits(hkdf("ace room"), main, 128))].map(b => b.toString(16).padStart(2, "0")).join("");
  const hello = await crypto.subtle.deriveKey(hkdf("ace hello"), main, { name: "HMAC", hash: "SHA-256", length: 256 }, false, ["sign", "verify"]);
  return { main, room, hello };
}
const store = () => new Promise((yes, no) => { const r = indexedDB.open("ace", 1); r.onupgradeneeded = () => r.result.createObjectStore("k"); r.onsuccess = () => yes(r.result); r.onerror = () => no(r.error); });
async function kept(mode, act) { const db = await store(); return new Promise((yes, no) => { const t = db.transaction("k", mode), r = act(t.objectStore("k")); t.oncomplete = () => { db.close(); yes(r && r.result); }; t.onerror = () => no(t.error); }); }

// ---- the link
// It looks after itself. The relay runs in more than one copy, so when nobody answers within a moment it hangs up and
// dials again. A socket lives five minutes at most: a new one takes over before that. What is said is numbered and kept
// until the PC has it, so a gap loses nothing, and one of up to two and a half seconds is not even mentioned.
const u32 = n => new Uint8Array([n >>> 24, n >>> 16 & 255, n >>> 8 & 255, n & 255]), n32 = b => (b[0] << 24 | b[1] << 16 | b[2] << 8 | b[3]) >>> 0;
class Link {
  constructor(keys, on, soft = false) {
    Object.assign(this, { keys, on, soft, open: false, ready: false, closed: false, ws: null, next: null, wait: 0, tries: 0, alone: 0, knocked: 0, lostAt: Date.now(), told: false, far: false, lost60: false,
      me: crypto.getRandomValues(new Uint32Array(1))[0], theirs: null, rel: false, seq: 0, got: 0, acked: 0, unacked: [], held: [], heard: 0, spoke: 0 });
    this.dial(); this.beat = setInterval(() => this.tend(), 400);
  }
  dial() {
    if (this.closed || this.next) return;
    const ws = this.next = new WebSocket(`${location.protocol === "http:" ? "ws" : "wss"}://${location.host}/api/ws?room=${this.keys.room}&as=phone${this.soft ? "&soft=1" : ""}`);
    ws.binaryType = "arraybuffer"; ws.born = Date.now(); ws.life = 235000 + Math.random() * 15000; ws.queue = Promise.resolve();
    ws.onmessage = e => {
      if (this.next === ws && typeof e.data === "string" && JSON.parse(e.data).peer) {   // the PC is on this copy
        const old = this.ws; this.ws = ws; this.next = null; this.alone = this.tries = 0; if (old) this.leave(old);
      }
      ws.queue = ws.queue.then(() => this.ws === ws && this.take(ws, e.data)).catch(() => this.fail(ws));
    };
    ws.onclose = () => this.fail(ws);
  }
  leave(ws) { ws.onclose = ws.onmessage = null; try { ws.close(); } catch (e) { /* closing */ } }
  fail(ws) {   // this socket is of no more use: dial again, at once if it was the one in use
    if (ws !== this.ws && ws !== this.next) return;
    this.leave(ws);
    if (ws === this.ws) { this.ws = null; this.lost(); this.wait = 0; } else { this.next = null; if (Date.now() - ws.born < 1000) this.wait = Date.now() + Math.min(8000, 400 * 1.6 ** this.tries++); }
    if (this.wait <= Date.now()) this.dial();
  }
  lost() { if (this.ready) this.lostAt = Date.now(); this.open = this.ready = false; this.out = this.in = null; }
  knock() { this.knocked = Date.now(); if (!document.hidden) fetch(`/api/ws?knock=${this.keys.room}${this.soft ? "&soft=1" : ""}`, { cache: "no-store" }).catch(() => {}); }   // a page left open in the background does not call the PC
  hurry() { if (!this.closed && !(this.ready && Date.now() - this.heard < 3000)) { this.alone = this.tries = this.wait = 0; if (this.ws && !this.ready) this.fail(this.ws); else if (this.ws && this.rel) this.fail(this.ws); else this.dial(); } }   // the page is looked at again, or the phone is back online
  tend() {
    if (this.closed) return;
    const now = Date.now(), { ws, next } = this;
    if (next) {   // nobody on this copy: try for another. An old socket that is still good is kept meanwhile.
      const patience = ws || this.alone < 16 ? 650 + Math.random() * 300 : this.alone < 40 ? 5000 : 15000;
      if (next.readyState === 1 ? now - (next.up = next.up || now) > patience : now - next.born > 9000) { this.leave(next); this.next = null; if (!ws) this.alone++; }
    }
    if (!this.next && (!this.ws ? now >= this.wait : now - ws.born > ws.life)) this.dial();
    if (!this.ws && now - this.knocked > 3000) this.knock();
    if (ws && (this.gone && now - this.gone > 900 || !this.open && now - ws.met > 6000 || this.ready && this.rel && now - this.heard > 11000)) return this.fail(ws);
    if (this.ready && this.rel && (this.got !== this.acked || now - this.spoke > 3500)) { this.acked = this.got; this.raw(75, u32(this.got)); }
    if (!this.ready && !this.told && now - this.lostAt > 2500) { this.told = true; this.on.down(); }
    if (!this.ready && !this.far && now - this.lostAt > 14000) { this.far = true; if (this.on.far) this.on.far(); }
    if (!this.ready && !this.lost60 && now - this.lostAt > 60000) { this.lost60 = true; if (this.on.gone) this.on.gone(); }
  }
  end() { this.closed = true; clearInterval(this.beat); for (const ws of [this.ws, this.next]) if (ws) this.leave(ws); }
  async take(ws, data) {
    if (typeof data === "string") {
      const note = JSON.parse(data); this.lost(); this.gone = note.peer ? 0 : Date.now(); ws.met = Date.now();
      if (note.peer) { this.mine = crypto.getRandomValues(new Uint8Array(16)); ws.send(join([1], this.mine, await this.tag("phone", this.mine))); }
      return;
    }
    const bytes = new Uint8Array(data);
    if (bytes[0] === 1 && bytes.length === 33 && this.mine && !(this.in && this.seen)) {   // sockets that replace each other can bring more than one greeting: until something was read, the last counts
      const theirs = bytes.slice(1, 17), good = await this.tag("pc", theirs);
      if (!good.every((b, i) => b === bytes[17 + i])) return this.fail(ws);
      const salt = join(this.mine, theirs), key = info => crypto.subtle.deriveKey(hkdf(info, salt), this.keys.main, { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
      this.out = await key("phone to pc"); this.in = await key("pc to phone"); this.sent = this.seen = 0;
      const check = new DataView(await crypto.subtle.deriveBits(hkdf("check", salt), this.keys.main, 32)).getUint32(0) % 10000;
      this.open = true; this.heard = Date.now(); this.on.up(String(check).padStart(4, "0"));
    } else if (bytes[0] === 2 && this.in) {
      const count = Number(new DataView(data).getBigUint64(1));
      if (count <= this.seen) return;                     // an old message played again
      let plain; try { plain = new Uint8Array(await crypto.subtle.decrypt({ name: "AES-GCM", iv: join(new Uint8Array(4), bytes.slice(1, 9)), additionalData: bytes.slice(0, 1) }, this.in, bytes.slice(9))); }
      catch (e) { if (this.seen) throw e; return; }   // still under the keys of the greeting before
      this.seen = count; this.heard = Date.now();
      if (plain[0] === 75) { const n = n32(plain.subarray(1)); this.unacked = this.unacked.filter(m => m[0] > n); }
      else if (plain[0] !== 82) this.got1(plain);
      else { const n = n32(plain.subarray(1)); if (n > this.got) { this.got = n; this.got1(plain.slice(5)); } else this.acked = -1; }   // one that came twice is only acknowledged again
    }
  }
  got1(plain) {
    const on = this.on, kind = plain[0], body = plain.slice(1);
    if (kind === 74) on.note(JSON.parse(dec.decode(body))); else if (kind === 73) on.picture(body); else if (kind === 68 && on.parts) on.parts(body); else if (kind === 86 && on.voice) on.voice(body); else if (kind === 70 && on.file) on.file(body);
  }
  async tag(who, nonce) { return new Uint8Array(await crypto.subtle.sign("HMAC", this.keys.hello, join(enc.encode(who), nonce))).slice(0, 16); }
  raw(kind, body) {
    const { ws, out } = this; this.spoke = Date.now();
    this.sending = (this.sending || Promise.resolve()).then(async () => {
      if (!out || this.out !== out || !ws || ws.readyState !== 1) return;
      const count = new Uint8Array(8); new DataView(count.buffer).setBigUint64(0, BigInt(++this.sent));
      const sealed = await crypto.subtle.encrypt({ name: "AES-GCM", iv: join(new Uint8Array(4), count), additionalData: new Uint8Array([2]) }, out, join([kind], body));
      ws.send(join([2], count, new Uint8Array(sealed)));
    }).catch(() => {});
  }
  // Let in: from here everything goes through. rel: the PC numbers messages too, and got is the last of ours it has.
  admit(rel) {
    const now = Date.now(); Object.assign(this, { ready: true, told: false, far: false, lost60: false, heard: now });
    if (rel) {
      if (this.theirs !== rel.e) { this.theirs = rel.e; this.got = 0; }
      this.rel = true; this.unacked = this.unacked.filter(m => m[0] > rel.got && now - m[2] < 30000);   // what is older than that is no longer meant
      for (const m of this.unacked) this.raw(82, join(u32(m[0]), m[1]));
    }
    for (const [kind, body, at] of this.held.splice(0)) if (now - at < 30000) this.send(kind, body);
  }
  send(kind, body, loose = false) {   // loose: only worth sending now
    if (loose) { if (this.ready) this.raw(kind, body); return; }
    if (!this.rel) { if (this.ready) this.raw(kind, body); else if (this.held.push([kind, body, Date.now()]) > 300) this.held.shift(); return; }
    const m = [++this.seq, join([kind], body), Date.now()]; if (this.unacked.push(m) > 400) this.unacked.shift();
    if (this.ready) this.raw(82, join(u32(m[0]), m[1]));
  }
  note(what, loose = false) { this.send(74, enc.encode(JSON.stringify(what)), loose); }
  first(what) { if (this.open) this.raw(74, enc.encode(JSON.stringify(what))); }   // before being let in: the PIN, or pairing
}

// ---- looks and choices, kept on this phone only
const prefs = Object.assign({ me: "", colour: 0, aloud: true, saver: false, hold: false }, JSON.parse(localStorage.getItem("prefs") || "{}"));
const save = () => { localStorage.setItem("prefs", JSON.stringify(prefs)); dress(); };
function dress() {
  document.body.className = "c" + prefs.colour;
  const h = new Date().getHours(), day = h < 5 ? "Still up" : h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
  $("hello").textContent = prefs.me ? `${day}, ${prefs.me}` : pc.name || "Ace";
  $("me").value = prefs.me; $("aloud").checked = prefs.aloud; $("saver").checked = prefs.saver; $("hold").checked = prefs.hold;
  [...$("colours").children].forEach((b, i) => { b.classList.toggle("on", i === prefs.colour); b.setAttribute("aria-pressed", i === prefs.colour); });
}
const pc = { name: "" };
let link = null, pin = "", inside = false;

// ---- getting in
function gate(title, text, { form = false, pair = false, note = "", forget = false } = {}) {
  show("desk", false); show("start"); $("gateTitle").textContent = title; $("gateText").textContent = text; show("gateForm", form); show("nameRow", pair); show("pin2Row", pair); show("code", false); show("forget", forget); show("how", false); show("scanner", false); $("gateNote").textContent = note; $("pin").value = $("pin2").value = "";
}
async function pair(raw) {
  gate("Connect this phone", "Pick a PIN. You will type it each time you open this page, so a lost phone is not a way into your PC.", { form: true, pair: true });
  $("phoneName").value = /iPhone/.test(navigator.userAgent) ? "iPhone" : /iPad/.test(navigator.userAgent) ? "iPad" : "Phone";
  const answer = await new Promise(done => { $("gateForm").onsubmit = e => {
    e.preventDefault(); const p = $("pin").value;
    if (!/^\d{4,8}$/.test(p)) return void ($("gateNote").textContent = "Use 4 to 8 digits.");
    if (/^(\d)\1+$/.test(p) || "0123456789".includes(p) || "9876543210".includes(p)) return void ($("gateNote").textContent = "That one is too easy to guess.");
    if (p !== $("pin2").value) return void ($("gateNote").textContent = "The two PINs are not the same.");
    done({ pin: p, name: $("phoneName").value.trim() || "Phone" });
  }; });
  pin = answer.pin; show("gateForm", false); $("gateText").textContent = "Reaching your PC."; $("gateNote").textContent = "";
  link = new Link(await keysFrom(raw), {
    up(check) { $("gateText").textContent = "Connecting."; link.first({ t: "pair", name: answer.name, pin });
      clearTimeout(pair.old); pair.old = setTimeout(() => { if (link && link.open && !$("start").hidden) { $("gateText").textContent = "Your PC has an older Ace, which asks first. Check that it shows this number, then press Allow there."; $("code").textContent = check; show("code"); } }, 5000); },
    down() { $("gateText").textContent = "Lost the PC for a moment. Trying again."; show("code", false); }, picture() {},
    async note(n) {
      clearTimeout(pair.old);
      if (n.t === "no") { link.end(); return gate("Not connected", n.text || "The PC said no. Make a new code there and scan it."); }
      if (n.t !== "paired") return;
      const keys = await keysFrom(b64(n.key)); link.end();
      await kept("readwrite", s => s.put({ ...keys, name: n.pc }, "pc")); pc.name = n.pc; enter(keys);
    } });
}
function askPin(keys, note = "") {
  gate(pc.name ? `Open ${pc.name}` : "Welcome back", "Type your PIN.", { form: true, note, forget: true }); $("pin").focus();
  typed = false; reach(keys); $("pin").oninput = () => reach(keys);
  $("gateForm").onsubmit = e => { e.preventDefault(); pin = $("pin").value; if (pin) enter(keys); };
}
let typed = false;   // the PIN was typed: until then the PC is only reached, and shows and does nothing
function enter(keys) {
  if (document.activeElement) document.activeElement.blur();
  typed = true; inside = false; show("start", false); show("desk"); dress(); state("Reaching your PC");
  if (link && !link.closed && link.keys.room === keys.room) { link.soft = false; link.knock(); if (link.open) { state("Checking your PIN"); hello(); } } else reach(keys);
}
const hello = () => link.first({ t: "pin", pin, rel: { e: link.me, got: link.theirs === null ? 0 : link.got, of: link.theirs } });
function reach(keys) {   // a page left at the PIN lets go of the PC after two minutes, and reaches it again at the first digit
  clearTimeout(reach.rest); reach.rest = setTimeout(() => { if (!typed && link) link.end(); }, 120000);
  if (link && !link.closed && link.keys.room === keys.room) return;
  if (link) link.end();
  link = new Link(keys, {
    up() { if (typed) { if (!inside) state("Checking your PIN"); hello(); } },
    down() { if (!typed) return; state(pc.was ? "Reconnecting" : "Reaching your PC"); inside = false; unmark(); },
    far() { const w = prefs.wakes ? "Opening Ace on your PC. This can take half a minute." : "Can't reach your PC. Is it on and online?"; if (typed) state(w); else $("gateNote").textContent = w; },
    gone() { const w = "Can't reach your PC. It has to be on, awake and online."; if (typed) state(w); else $("gateNote").textContent = w; }, picture: draw, parts, voice: play, file: filePiece,
    note(n) {
      if (n.t === "wrong") { link.end(); hang(); return n.left ? askPin(keys, `That PIN is not right. ${n.left} ${n.left === 1 ? "try" : "tries"} left.`) : forget("Too many wrong PINs, so your PC removed this phone. Connect it again from the PC."); }
      if (n.t === "removed") { link.end(); hang(); return forget("This phone was removed on your PC."); }
      if (n.t === "bye" && !typed) return link.end();
      if (n.t === "bye") { link.end(); hang(); return askPin(keys, n.text || "Your PC ended the connection."); }
      if (n.t === "in") { link.admit(n.rel); $("gateNote").textContent = ""; choices(n.set); working(n.working); show("again", !!n.restart); if (!!n.wake !== !!prefs.wakes) { prefs.wakes = !!n.wake; save(); } pc.photo = +n.photo || 0; if (inside) { look(); sendShots(true); return; } inside = pc.was = true; setTimeout(() => sendShots(true), 0); pc.name = n.pc; pc.voice = !!n.voice; pc.home = !!n.home; pc.quick = !!n.quick; pc.push = n.push || ""; pc.point = !!n.point; show("clips", !!n.clip); show("snap", !!n.photo); buzzing(true); unmark(); show("toHome", pc.home && !APP); if (pc.home && !APP && !prefs.homeShown && matchMedia("(pointer: coarse)").matches) { prefs.homeShown = true; save(); toHome(); } dress(); doing(); show("next", n.screens > 1); place(); look(); return; }
      if (n.t === "home") return homeReady(n.key);
      if (n.t === "clip") return clip.got && clip.got(n.text || "");
      if (n.t === "key") return void keysFrom(b64(n.key)).then(k => kept("readwrite", s => s.put({ ...k, name: pc.name }, "pc")));
      heard(n);
    } }, !typed);
}
async function forget(note = "") { if (link) link.end(); hang(); link = null; await kept("readwrite", s => s.delete("pc")); welcome(note); }
// ---- on the home screen. An iPhone gives an app there storage of its own, so it cannot see what this page
// remembers. The PC makes a key for it, which goes along in the address the icon is made from. The PC swaps that
// key for another the first time the app is opened, so what stays in the icon opens nothing.
const APP = navigator.standalone === true || matchMedia("(display-mode: standalone)").matches, APPLE = /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Mac/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
function toHome() {
  show("homeSteps", false); if ($("options").open) $("options").close(); if (!$("home").open) $("home").showModal();
  if (APPLE) { $("homeText").textContent = "Getting it ready."; link.note({ t: "home" }); }
  else if (toHome.ask) { toHome.ask.prompt(); $("homeText").textContent = "Press Install when your browser asks."; }
  else $("homeText").textContent = "Open your browser's menu and choose Add to Home screen, or Install app. It stays connected to your PC.";
}
function homeReady(key) { history.replaceState(null, "", "#h=" + key); $("homeText").textContent = "Leave this open and do this now:"; show("homeSteps"); }
async function adopt(raw) {
  const keys = await keysFrom(raw);
  if (await kept("readonly", s => s.get("used")).catch(() => "") === keys.room) return false;   // from before: the PC no longer knows it
  await kept("readwrite", s => { s.put(keys.room, "used"); return s.put({ ...keys, name: "" }, "pc"); }); askPin(keys); return true;
}
function welcome(note = "") {   // nothing is connected yet: how to put it on the home screen, and the scan
  gate(APP ? "Connect to your PC" : "Ace on your phone", "", { note }); show("how"); show("howApp", !APP); show("howApple", APPLE); show("howOther", !APPLE);
  $("howTitle").textContent = APP ? "You do this once" : "2. Connect it to your PC, once";
}
async function scan() {
  const say = text => { $("gateNote").textContent = text; }, eye = $("eye"); say("");
  let stream; try { stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1280 }, height: { ideal: 1280 } } }); }
  catch (e) { return say("The camera is not allowed for this page. Allow it in your phone's settings, or scan the code with the phone's own camera."); }
  let live = true; const stop = () => { live = false; stream.getTracks().forEach(t => t.stop()); eye.srcObject = null; };
  show("how", false); show("scanner"); $("scanStop").onclick = () => { stop(); welcome(); };
  try {
    if (!window.jsQR) await new Promise((yes, no) => { const s = document.createElement("script"); s.src = "jsqr.js"; s.onload = yes; s.onerror = no; document.head.append(s); });
    eye.srcObject = stream; await eye.play();
  } catch (e) { if (live) { stop(); welcome("The scanner did not start. Try again."); } return; }
  const c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true });
  while (live) {
    const side = Math.min(eye.videoWidth, eye.videoHeight), size = c.width = c.height = Math.min(720, side);
    if (side) {
      g.drawImage(eye, (eye.videoWidth - side) / 2, (eye.videoHeight - side) / 2, side, side, 0, 0, size, size);
      const seen = jsQR(g.getImageData(0, 0, size, size).data, size, size, { inversionAttempts: "dontInvert" });
      if (seen && live) { const m = /#p=([\w-]{43})$/.exec(seen.data); if (m) { stop(); return pair(b64(m[1])); } say("That is a different code. Use the one Ace shows on your PC."); }
    }
    await new Promise(r => setTimeout(r, 120));
  }
}
const state = (text, on = false) => { $("link").textContent = text; $("link").classList.toggle("on", on); };
// What Ace is at, in the place where it says "Connected": also for somebody who types and has no call going.
let typedAt = 0;   // when the last typed words went off, until something comes back
function doing() { if (inside && link && !link.closed) state(!$("stop").disabled || $("stop").textContent === "Stopping" ? "Working" : typedAt && Date.now() - typedAt < 60000 ? "Thinking" : "Connected", true); }
setInterval(() => { if (typedAt && Date.now() - typedAt >= 60000) { typedAt = 0; doing(); } }, 5000);

// ---- the PC's screen: fitted to this one. Pinch or scroll to zoom, drag to move, double tap for fill and fit.
let drawing = false, asked = "";
const shot = { zoom: 1, x: 0, y: 0 }, fingers = new Map();
const fit = () => { const v = $("view"), s = $("screen"); return Math.min(s.clientWidth / v.width, s.clientHeight / v.height); };
const fill = () => { const v = $("view"), s = $("screen"); return Math.max(s.clientWidth / v.width, s.clientHeight / v.height) / fit(); };
function lay() {
  const v = $("view"), s = $("screen"), size = fit() * shot.zoom, w = v.width * size, h = v.height * size, tall = s.clientHeight > s.clientWidth;
  if (!s.clientWidth) return;
  shot.x = w <= s.clientWidth ? (s.clientWidth - w) / 2 : Math.min(0, Math.max(s.clientWidth - w, shot.x));
  // held upright, the picture sits near the top and leaves the rest for the chat
  shot.y = h <= s.clientHeight ? (tall ? Math.min(56, (s.clientHeight - h) / 2) : (s.clientHeight - h) / 2) : Math.min(0, Math.max(s.clientHeight - h, shot.y));
  v.style.transform = `translate(${shot.x}px, ${shot.y}px) scale(${size})`; placeMark();
  $("zoom").textContent = shot.zoom > 1.01 ? "Fit" : "Fill";
}
function zoomTo(zoom, cx, cy) {   // keeps the point under the fingers where it is
  const old = shot.zoom; shot.zoom = Math.max(1, Math.min(8, zoom)); const by = shot.zoom / old;
  shot.x = cx - (cx - shot.x) * by; shot.y = cy - (cy - shot.y) * by; lay(); clearTimeout(zoomTo.timer); zoomTo.timer = setTimeout(look, 400);
}
const flip = (x, y) => zoomTo(shot.zoom > 1.01 ? 1 : Math.max(1.6, fill()), x ?? $("screen").clientWidth / 2, y ?? $("screen").clientHeight / 2);
function look() {   // tells the PC how large the picture is shown here, so it is sharp and no larger than needed
  if (!inside) return;
  const v = $("view"), k = fit() * shot.zoom * Math.min(3, devicePixelRatio || 1), size = n => Math.max(480, Math.min(1920, Math.ceil(n * k / 160) * 160));
  link.note({ t: "view", on: !document.hidden, slow: prefs.saver, aloud: prefs.aloud, w: size(v.width), h: size(v.width), parts: true });
}
async function draw(bytes) {
  if (!drawing) { drawing = true; try {
    const picture = await createImageBitmap(new Blob([bytes], { type: "image/jpeg" })), view = $("view");
    if (view.width !== picture.width || view.height !== picture.height) {
      const turned = Math.abs(view.width / view.height - picture.width / picture.height) > 0.02;
      view.width = picture.width; view.height = picture.height; if (turned) shot.zoom = 1; lay();
    }
    view.getContext("2d").drawImage(picture, 0, 0); picture.close(); show("screenNote", false);
  } catch (e) { /* the next one will do */ } drawing = false; }
  link.note({ t: "got" }, true);
}
// Only what changed on the PC comes over: [width, height], then for each part [x, y, length, JPEG]. In order, none left out.
let painting = Promise.resolve();
function parts(bytes) {
  painting = painting.then(async () => {
    const d = new DataView(bytes.buffer, bytes.byteOffset, bytes.length), wide = d.getUint16(0), high = d.getUint16(2), todo = []; let at = 4;
    while (at < bytes.length) { const x = d.getUint16(at), y = d.getUint16(at + 2), size = d.getUint32(at + 4); at += 8; todo.push(createImageBitmap(new Blob([bytes.subarray(at, at + size)], { type: "image/jpeg" })).then(p => [x, y, p])); at += size; }
    const ready = await Promise.all(todo), view = $("view");
    if (view.width !== wide || view.height !== high) { const turned = Math.abs(view.width / view.height - wide / high) > 0.02; view.width = wide; view.height = high; if (turned) shot.zoom = 1; lay(); }
    const g = view.getContext("2d"); for (const [x, y, p] of ready) { g.drawImage(p, x, y); p.close(); } show("screenNote", false); parts.count = (parts.count || 0) + 1;
  }).catch(() => {}).then(() => link && link.note({ t: "got" }, true));
}
function touchScreen() {
  const s = $("screen"); let tapped = 0, moved = 0;
  s.onpointerdown = e => { if (e.target.closest("button")) return; s.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); moved = fingers.size > 1 ? 99 : 0; };
  s.onpointermove = e => {
    const was = fingers.get(e.pointerId); if (!was) return;
    const now = [e.clientX, e.clientY], other = [...fingers].find(([id]) => id !== e.pointerId);
    if (other) { const o = other[1], far = p => Math.hypot(p[0] - o[0], p[1] - o[1]); zoomTo(shot.zoom * far(now) / (far(was) || 1), (now[0] + o[0]) / 2, (now[1] + o[1]) / 2); }
    else { shot.x += now[0] - was[0]; shot.y += now[1] - was[1]; moved += Math.hypot(now[0] - was[0], now[1] - was[1]); lay(); }
    fingers.set(e.pointerId, now);
  };
  s.onpointerup = s.onpointercancel = e => { if (!fingers.delete(e.pointerId) || moved > 10 || e.type !== "pointerup") return; if (Date.now() - tapped < 350) { tapped = 0; clearTimeout(touchScreen.one); flip(e.clientX, e.clientY); } else { tapped = Date.now(); touchScreen.one = setTimeout(mark, 360, e.clientX, e.clientY); } };
  s.onwheel = e => { e.preventDefault(); zoomTo(shot.zoom * Math.exp(-e.deltaY / 400), e.clientX, e.clientY); };
}

// ---- pointing: one tap marks a spot on the picture, which then can be clicked, asked about, or talked about ("type my name here")
let spot = null;
function mark(cx, cy) {
  const r = $("view").getBoundingClientRect(), x = (cx - r.x) / r.width, y = (cy - r.y) / r.height;
  if (!inside || !pc.point || x < 0 || y < 0 || x > 1 || y > 1) return unmark();
  spot = [x, y]; show("spot"); placeMark(); link.note({ t: "point", x, y });
}
function unmark(tell) { if (spot && tell && inside) link.note({ t: "point", act: "off" }); spot = null; show("spot", false); }
function placeMark() {   // the buttons stay on the screen, and clear of the chat where there is room
  if (!spot) return;
  const v = $("view"), s = $("screen"), size = fit() * shot.zoom, x = shot.x + spot[0] * v.width * size, y = shot.y + spot[1] * v.height * size, d = $("spot").lastElementChild;
  $("spot").style.transform = `translate(${x}px, ${y}px)`;
  const w = d.offsetWidth, p = $("panel").getBoundingClientRect(), o = s.getBoundingClientRect(), low = y + 74 < s.clientHeight && !(o.y + y + 70 > p.y && o.y + y < p.y + p.height && p.width > o.width * 0.8);
  d.style.left = Math.max(8, Math.min(s.clientWidth - w - 8, x - w / 2)) - x + "px"; d.style.top = (low ? 24 : Math.max(8 - y, -64)) + "px";
}

// ---- photos: made smaller here, sent to the PC encrypted, and kept there. Opening the camera puts this page to sleep and the
// link drops, so a photo is held on to until the PC says that it is there, and sent again after a break.
let shots = [];
async function photo(file) {
  if (!file) return;
  try {
    const p = await createImageBitmap(file), k = Math.min(1, 1800 / Math.max(p.width, p.height)), c = document.createElement("canvas");
    c.width = Math.round(p.width * k); c.height = Math.round(p.height * k); c.getContext("2d").drawImage(p, 0, 0, c.width, c.height); p.close();
    const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.86)), bytes = new Uint8Array(await blob.arrayBuffer());
    const i = new Image(); i.alt = "The photo you sent"; i.src = URL.createObjectURL(blob); i.onload = () => { $("log").scrollTop = $("log").scrollHeight; }; $("log").append(i);
    const state = document.createElement("p"); state.className = "step sent"; $("log").append(state);
    shots.push({ id: crypto.randomUUID(), bytes, state, at: 0, tries: 0 }); sendShots();
    $("text").placeholder = "Ask about the photo"; setTimeout(() => { $("text").placeholder = "Ask, or say what to do"; }, 60000);
  } catch (e) { line("That photo could not be read here.", "step"); }
}
function sendShots(again = false) {   // again: the link was away, so what was on its way may not have arrived
  for (const s of [...shots]) {
    if (!inside) { s.state.textContent = "Waiting for your PC. It goes by itself when the PC is back."; continue; }
    if (!again && s.at && Date.now() - s.at < 45000) continue;
    if (s.tries++ > 7) { shots = shots.filter(x => x !== s); s.state.textContent = "This photo didn't reach your PC. Pick it again to try once more."; continue; }
    s.at = Date.now(); s.state.textContent = "Sending to your PC";
    if (pc.photo > 1) link.note({ t: "photo", id: s.id });
    for (let at = 0, size = 120000; at < s.bytes.length; at += size) link.send(80, join([at + size >= s.bytes.length ? 1 : 0], s.bytes.subarray(at, at + size)));
    if (!(pc.photo > 1)) { shots = shots.filter(x => x !== s); s.state.textContent = "Sent to your PC"; }   // an older Ace does not say when it is there
  }
}
setInterval(() => { if (shots.length) sendShots(); }, 5000);
function photoThere(n) {
  const s = shots.find(x => x.id === n.id); if (!s) return;
  if (!n.ok) { s.at = 0; s.tries += 4; return sendShots(); }
  shots = shots.filter(x => x !== s); s.state.textContent = "On your PC"; s.bytes = null;
}

// ---- files from the PC: asked about first, then put together here and handed to the phone
const coming = { bits: [], size: 0, note: null, card: null };
const sized = n => n > 1e6 ? (n / 1e6).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1000)) + " KB";
function offered(n) {
  document.querySelectorAll("#log .file button").forEach(b => b.closest(".file").remove());
  const p = document.createElement("p"), row = document.createElement("div"), yes = document.createElement("button"), no = document.createElement("button");
  p.className = "file"; p.append(`${n.name} (${sized(n.size)})`, row); yes.textContent = "Send it here"; yes.className = "go"; no.textContent = "No"; row.append(yes, no);
  yes.onclick = () => { Object.assign(coming, { bits: [], size: 0, note: n, card: p }); row.textContent = "Coming, 0%"; link.note({ t: "fetch", id: n.id, yes: true }); };
  no.onclick = () => { p.remove(); link.note({ t: "fetch", id: n.id, yes: false }); };
  $("log").append(p); $("log").scrollTop = $("log").scrollHeight; if (prefs.folded) { prefs.folded = false; place(); }
}
function filePiece(bytes) {
  if (!coming.note) return;
  coming.bits.push(bytes.slice(1)); coming.size += bytes.length - 1; link.note({ t: "fgot" });
  const row = coming.card.lastElementChild; row.textContent = `Coming, ${Math.min(99, Math.round(coming.size / Math.max(1, coming.note.size) * 100))}%`;
  if (!(bytes[0] & 1)) return;
  const { name } = coming.note, kind = { pdf: "application/pdf", jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", txt: "text/plain", docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document" }[name.split(".").pop().toLowerCase()] || "application/octet-stream";
  const file = new File(coming.bits, name, { type: kind }); coming.note = null; coming.bits = []; row.textContent = "";
  let can = false; try { can = APPLE && navigator.canShare && navigator.canShare({ files: [file] }); } catch (e) { /* not here */ }
  if (can) { const b = document.createElement("button"); b.className = "go"; b.textContent = "Save or open"; b.onclick = () => navigator.share({ files: [file] }).catch(() => {}); row.append(b); }   // an iPhone keeps a download from an app like this to itself, so it goes by the Share sheet
  else { const l = document.createElement("a"); l.href = URL.createObjectURL(file); l.download = name; l.textContent = "Save " + name; row.append(l); }
}

// ---- a buzz when Ace needs you, or is done, with this page closed. The PC sends it itself, sealed for this phone.
async function buzzing(refresh) {
  const say = text => { $("buzzNote").textContent = text; show("buzzNote", !!text); }, can = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;
  show("buzz", !!pc.push); if (!pc.push) return say("");
  if (!can) { show("buzz", false); return say(APPLE && !APP ? "For a buzz when Ace needs you, put Ace on your home screen first." : "This browser cannot show notifications."); }
  try {
    const worker = await navigator.serviceWorker.register("sw.js"); await navigator.serviceWorker.ready;
    let sub = await worker.pushManager.getSubscription(); const mine = localStorage.getItem("buzzKey") === pc.push;
    if (sub && !mine) { await sub.unsubscribe(); sub = null; }                     // it was for another PC
    if (!refresh && sub) { await sub.unsubscribe(); link.note({ t: "push", sub: null }); sub = null; prefs.buzz = false; save(); }
    else if (!refresh || (prefs.buzz && !sub && Notification.permission === "granted")) {
      if (!refresh && await Notification.requestPermission() !== "granted") return say("Notifications are off for Ace. Turn them on in your phone's settings.");
      sub = await worker.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64(pc.push) }); localStorage.setItem("buzzKey", pc.push); prefs.buzz = true; save();
    }
    if (sub) { const s = sub.toJSON(); link.note({ t: "push", sub: { endpoint: s.endpoint, p256dh: s.keys.p256dh, auth: s.keys.auth } }); }
    $("buzz").textContent = sub ? "Stop buzzing me" : "Buzz me when Ace needs me"; say(sub ? "On. You get a buzz when a job is done or needs your okay." : "");
    if (refresh && !sub && prefs.buzz === undefined && Notification.permission === "default") { prefs.buzz = false; save(); offerBuzz(); }
  } catch (e) { say("That did not work on this phone."); }
}
function offerBuzz() {   // once, the first time
  const p = document.createElement("p"), row = document.createElement("div"), yes = document.createElement("button"), no = document.createElement("button");
  p.className = "file"; p.append("Want a buzz when a job is done or needs your okay?", row); yes.className = "go"; yes.textContent = "Yes"; no.textContent = "No thanks"; row.append(yes, no);
  yes.onclick = () => { p.remove(); buzzing(false).then(() => line($("buzzNote").textContent, "step")); }; no.onclick = () => p.remove(); $("log").append(p);
}

// ---- the chat, floating over the picture: drag it by its top, size it by its corner, or hide it to a small pill
const room = () => {   // what can be seen: without the keyboard, the notch and the bar at the bottom of an iPhone
  const v = window.visualViewport || { width: innerWidth, height: innerHeight, offsetLeft: 0, offsetTop: 0 }, s = getComputedStyle($("desk")), n = side => parseFloat(s["padding" + side]) || 0;
  const low = v.height < innerHeight - 100 ? 0 : n("Bottom"); return [v.width - n("Left") - n("Right"), v.height - n("Top") - low, (v.scale > 1.02 ? 0 : v.offsetLeft) + n("Left"), (v.scale > 1.02 ? 0 : v.offsetTop) + n("Top")];
};
function whole() {   // should the phone have zoomed the page in anyway, everything is laid out in the part that can be seen
  const v = window.visualViewport, d = $("desk").style; if (!v) return;
  const zoomed = v.scale > 1.02; d.left = zoomed ? v.offsetLeft + "px" : ""; d.top = zoomed ? v.offsetTop + "px" : ""; d.right = d.bottom = zoomed ? "auto" : ""; d.width = zoomed ? v.width + "px" : ""; d.height = zoomed ? v.height + "px" : "";
}
function place() {
  whole();
  const p = $("panel"), [w, h, ox, oy] = room(), at = prefs.at || (w > h ? [1, 1] : [0.5, 1]);
  if (!w) return;
  p.classList.toggle("folded", !!prefs.folded); $("fold").textContent = prefs.folded ? "Open" : "Hide"; $("fold").setAttribute("aria-expanded", !prefs.folded);
  const size = prefs.size || [Math.min(380, w * 0.94), w > h ? h * 0.86 : Math.min(460, h * 0.52)];
  p.style.width = prefs.folded ? "" : Math.max(270, Math.min(w - 12, size[0])) + "px"; p.style.height = prefs.folded ? "" : Math.max(230, Math.min(h - 12, Math.max(size[1], $("asking").hidden ? 0 : 470))) + "px";   // room for a question and its buttons
  // kept as a share of the free space, so it stays on the screen when the phone is turned or the keyboard opens
  p.style.left = ox + 6 + at[0] * Math.max(0, w - 12 - p.offsetWidth) + "px"; p.style.top = oy + 6 + at[1] * Math.max(0, h - 12 - p.offsetHeight) + "px";
}
function floating() {
  const p = $("panel"), pull = (handle, start, move) => {
    let from = null;
    handle.onpointerdown = e => { if (e.target.closest("button")) return; e.preventDefault(); handle.setPointerCapture(e.pointerId); from = [e.clientX, e.clientY, ...start()]; p.classList.add("held"); };
    handle.onpointermove = e => { if (from) { move(e.clientX - from[0], e.clientY - from[1], from[2], from[3]); place(); } };
    handle.onpointerup = handle.onpointercancel = () => { if (from) { from = null; p.classList.remove("held"); save(); } };
  };
  const share = (n, space) => space > 0 ? Math.max(0, Math.min(1, n / space)) : 0;
  pull($("grip"), () => [p.offsetLeft, p.offsetTop], (dx, dy, x, y) => { const [w, h, ox, oy] = room(); prefs.at = [share(x + dx - ox - 6, w - 12 - p.offsetWidth), share(y + dy - oy - 6, h - 12 - p.offsetHeight)]; });
  pull($("size"), () => [p.offsetWidth, p.offsetHeight], (dx, dy, w0, h0) => {
    const [w, h, ox, oy] = room(), x = p.offsetLeft - ox - 6, y = p.offsetTop - oy - 6; prefs.size = [Math.max(270, Math.min(w - 12 - x, w0 + dx)), Math.max(230, Math.min(h - 12 - y, h0 + dy))];
    prefs.at = [share(x, w - 12 - prefs.size[0]), share(y, h - 12 - prefs.size[1])]; });
  $("fold").onclick = () => { prefs.folded = !prefs.folded; save(); place(); };
  const again = () => { place(); lay(); clearTimeout(again.timer); again.timer = setTimeout(look, 400); };
  addEventListener("resize", again); if (window.visualViewport) { visualViewport.addEventListener("resize", again); visualViewport.addEventListener("scroll", () => { place(); lay(); }); }
}

// ---- the conversation
function line(text, kind = "") { const p = document.createElement("p"); p.textContent = text; p.className = kind; if (kind === "me" && call.on) call.sent = call.open = Date.now(); if (kind === "") { call.sent = call.open = 0; if (typedAt) { typedAt = 0; doing(); } } if ($("log").lastElementChild?.className === "step now") $("log").lastElementChild.remove(); $("log").append(p); while ($("log").childElementCount > 120) $("log").firstElementChild.remove(); $("log").scrollTop = $("log").scrollHeight; }
function heard(n) {
  if (n.t === "say") { line(n.text); say(n.text); } else if (n.t === "you") { line(n.text, "me"); call.mine = 0; if (sound.wait.length) { sound.skipped = sound.wait[0][1]; sound.wait = []; } }   // a reply to the half before it is not said any more
 else if (n.t === "step") line(n.now ? n.text + "..." : n.text, n.now ? "step now" : "step");
  else if (n.t === "work") { working(n.on); if (!n.on && $("log").lastElementChild?.className === "step now") $("log").lastElementChild.remove(); } else if (n.t === "limit") $("screenNote").textContent = n.text, show("screenNote");
  else if (n.t === "clear") show("asking", false);
  else if (n.t === "nothing") call.sent = call.open || 0;   // no words in what was sent: only a question before it is still thought about
  else if (n.t === "photo") photoThere(n);
  else if (n.t === "set") choices(n.set);
  else if (n.t === "ask") { line(n.text); say(n.text); }
  else if (n.t === "confirm") { call.sent = call.open = typedAt = 0; doing(); $("askText").textContent = n.pc ? `${n.text}\n\nThis one needs a click on the PC itself.` : n.text; $("yes").hidden = !!n.pc; show("asking"); if (prefs.folded) { prefs.folded = false; place(); } say(n.pc ? "This needs a click on the PC." : "Shall I?"); }
  else if (n.t === "stopping") { $("stop").textContent = "Stopping"; $("stop").disabled = true; } else if (n.t === "stuck") { line(n.text, "step"); $("stop").textContent = "Stop the job"; $("stop").disabled = false; show("stuck"); $("log").scrollTop = $("log").scrollHeight; }
  else if (n.t === "note") line(n.text, "step"); else if (n.t === "file") offered(n); else if (n.t === "past") { if (!$("log").querySelector("p:not(.file)")) n.items.forEach(i => line(i.text, i.me ? "me" : "")); } else if (n.t === "echo") call.echo = Math.min(4, call.echo * 2);
}
function send(text) { if (spot) setTimeout(unmark, 0); if (!link || link.closed || !pc.was) return line("Not connected yet. Give it a moment.", "step"); line(text, "me"); if (!inside) line("Your PC is out of reach right now. This goes to it if it is back within half a minute.", "step"); link.note({ t: "text", text }); typedAt = Date.now(); doing(); }

// ---- Ace's voice. The PC makes it and sends it in pieces, which are played one after the other here.
const PAUSE = 2.2, QUICK = 0.5, call = { on: false, muted: false, echo: 0.3, over: 0, learned: 0 }, sound = { ctx: null, next: 0, more: false, at: 0, turn: 0, skipped: 0, playing: new Set(), until: 0, loud: [], wait: [] };
const route = type => { try { if (navigator.audioSession) navigator.audioSession.type = type; } catch (e) { /* not on this phone */ } };
function unlock() {   // phones only allow sound after a tap, so every tap makes sure it is on
  if (!sound.ctx || sound.ctx.state === "closed") sound.ctx = new (window.AudioContext || window.webkitAudioContext)();
  if (!call.on && !call.dialling) route("playback");   // so an iPhone on silent still plays it
  if (sound.ctx.state !== "running") sound.ctx.resume().catch(() => {});
  return sound.ctx;
}
// You go first: a reply that comes while you are talking waits until you are done, and is dropped when what you said
// changes the question. So Ace's voice never lands on top of yours, and never ends up in the middle of your sentence.
const youTalk = () => call.on && !call.muted && Date.now() < (call.mine || 0);
function play(bytes) {
  if (bytes[1] === sound.skipped) { if (bytes[0] & 1) sound.more = false; return; }
  if (youTalk() || sound.wait.length) { if (sound.wait.push(bytes) > 80) sound.wait.shift(); return; }
  playNow(bytes);
}
function waited() { while (sound.wait.length && !youTalk()) playNow(sound.wait.shift()); }
function playNow(bytes) {
  const last = bytes[0] & 1, turn = bytes[1], rate = bytes[2] << 8 | bytes[3], ctx = sound.ctx;
  sound.at = Date.now(); sound.turn = turn; sound.more = !last;
  if (!ctx || !prefs.aloud || bytes.length < 6) return;
  if (ctx.state !== "running") ctx.resume().catch(() => {});
  const pcm = new DataView(bytes.buffer, bytes.byteOffset + 4), count = pcm.byteLength >> 1, piece = ctx.createBuffer(1, count, rate), out = piece.getChannelData(0);
  for (let i = 0; i < count; i++) out[i] = pcm.getInt16(i * 2, true) / 32768;
  const src = ctx.createBufferSource(); src.buffer = piece; src.connect(ctx.destination);
  sound.next = Math.max(ctx.currentTime + 0.06, sound.next); src.start(sound.next);
  for (let i = 0, step = rate >> 4; i < count; i += step) { let sum = 0, n = 0; for (let j = i; j < Math.min(count, i + step); j += 4, n++) sum += out[j] * out[j]; sound.loud.push([sound.next + i / rate, Math.sqrt(sum / n)]); }
  sound.next += piece.duration;
  sound.playing.add(src); src.onended = () => sound.playing.delete(src);
}
// Whether Ace is talking is worked out from the clock each time. Nothing waits to be told that it finished: that
// message sometimes never comes on a phone, and the call then stayed deaf.
const talking = () => Date.now() < sound.until || (!!sound.ctx && sound.ctx.state === "running" && sound.next + 0.4 > sound.ctx.currentTime) || (sound.more && Date.now() - sound.at < 6000);
function quiet() {
  sound.skipped = sound.more ? sound.turn : 0; sound.more = false; sound.next = 0; sound.wait = []; sound.until = 0; sound.loud = [];
  sound.playing.forEach(s => { try { s.stop(); } catch (e) { /* over already */ } }); sound.playing.clear();
  if (window.speechSynthesis) speechSynthesis.cancel(); if (link && pc.was) link.note({ t: "hush" });
}
function say(text) {   // only for a PC that cannot send its own voice
  if (pc.voice || !prefs.aloud || !window.speechSynthesis) return;
  const u = sound.words = new SpeechSynthesisUtterance(text.slice(0, 600));
  sound.until = Math.max(Date.now(), sound.until) + 1500 + u.text.length * 75; u.onend = u.onerror = () => { if (sound.words === u) sound.until = Date.now() + 300; }; speechSynthesis.speak(u);
}

// ---- talking: a call that stays open, as on the PC. The sound goes to the PC, which turns it into words itself.
async function microphone() {
  route("play-and-record");
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: { ideal: true }, noiseSuppression: { ideal: true }, autoGainControl: { ideal: true }, channelCount: { ideal: 1 } } });
  const track = stream.getAudioTracks()[0], has = track && track.getSettings ? track.getSettings() : {};
  if (has.echoCancellation === false) await track.applyConstraints({ echoCancellation: true, noiseSuppression: true, autoGainControl: true }).catch(() => {});
  if (call.stream) call.stream.getTracks().forEach(t => t.stop());
  if (call.node) { call.node.onaudioprocess = null; call.node.disconnect(); }
  const ctx = unlock(); await Promise.race([ctx.resume(), new Promise(r => setTimeout(r, 1000))]).catch(() => {});
  call.stream = stream; call.node = ctx.createScriptProcessor(4096, 1, 1); call.frame = Date.now();
  call.source = ctx.createMediaStreamSource(stream); call.source.connect(call.node); call.node.connect(ctx.destination);
  call.node.onaudioprocess = e => { const t = stream.getAudioTracks()[0]; if (t && t.readyState === "live" && !t.muted) call.frame = Date.now(); listen(e.inputBuffer.getChannelData(0), ctx.sampleRate); };
}
async function dial() {
  if (call.on || call.dialling) return;
  if (!navigator.mediaDevices?.getUserMedia) return line("This browser cannot use the microphone. Open this page in Safari or Chrome.", "step");
  call.dialling = true; unlock();
  try { await microphone(); }
  catch (e) { return line("The microphone is not allowed for this page. Allow it in the browser's settings for this site.", "step"); }
  finally { call.dialling = false; }
  Object.assign(call, { on: true, muted: false, bits: [], floor: null, loudAt: 0, talked: false, used: Date.now(), sent: 0, open: 0, mine: 0, was: false, over: 0, learned: 0 });
  show("call"); holdLook(); $("talk").disabled = true; $("mute").textContent = "Mute"; call.timer = setInterval(callState, 200);
}
// While Ace's voice plays, and for the moment it still hangs in the room, the microphone is not listened to at all. The
// one way through is speech clearly louder than what the microphone picks up of that voice, for a quarter of a second.
function listen(heard, rate) {
  const now = Date.now();
  if (!call.on) return;
  waited();
  if (prefs.hold) return held(heard, rate);
  if (call.muted || !link || link.closed) { call.bits = []; call.mine = 0; if (call.talked) { call.talked = false; if (pc.quick) link.note({ t: "hear", on: false }, true); } return; }
  let sum = 0; for (const v of heard) sum += v * v; const level = Math.sqrt(sum / heard.length), busy = talking();
  const small = shrink(heard, rate);
  if (busy) {
    if (!call.was) { call.was = true; call.over = 0; if (call.talked) { ship(call.bits); call.talked = false; } call.bits = []; }   // what you had said is sent as it was
    call.used = now; call.bits.push(small); while (call.bits.length > 6) call.bits.shift();
    call.over = louder(level) ? call.over + 1 : Math.max(0, call.over - 1);
    if (call.over < 3) return;
    call.over = 0; call.was = false; quiet(); call.loudAt = now; call.mine = now + 2600; call.talked = true; if (pc.quick) link.note({ t: "hear", on: true, over: true }, true);
    return;
  }
  if (call.was) { call.was = false; call.bits = []; return; }   // the last of its own voice
  call.floor = call.floor === null ? Math.min(level, 0.01) : level < call.floor * 2 ? call.floor * 0.95 + level * 0.05 : call.floor;
  call.bits.push(small);
  if (level > Math.max(0.006, call.floor * (call.talked ? 1.8 : 3))) { call.loudAt = now; call.mine = now + 2600; if (!call.talked && pc.quick) link.note({ t: "hear", on: true }, true); call.talked = true; call.used = now; }
  if (!call.talked) { while (call.bits.length > 6) call.bits.shift(); return; }        // keep the instant before the first word
  const long = call.bits.reduce((n, b) => n + b.length, 0) > 16000 * 55;
  // a newer PC gets each piece at a short pause and starts on it, while you can still go on
  if (now - call.loudAt > (pc.quick ? QUICK : PAUSE) * 1000 || long) { ship(call.bits); call.bits = []; call.talked = false; }
}
function shrink(heard, rate) {   // to what the PC listens to: 16000 numbers a second
  const step = rate / 16000, small = new Int16Array(Math.floor(heard.length / step));
  for (let i = 0; i < small.length; i++) { let a = 0, n = 0; for (let j = Math.floor(i * step); j < Math.floor((i + 1) * step); j++) { a += heard[j]; n++; } small[i] = Math.max(-1, Math.min(1, a / n)) * 32767; }
  return small;
}
// How much of its own voice comes back through the microphone is learned from every reply (as a share of what is being
// played), and speech has to be three times that. On a phone where the voice comes back as loud as you, only Skip stops it.
function louder(level) {
  if (!sound.ctx || Date.now() < sound.until) return false;   // the phone's own voice: how loud it is cannot be known
  const at = sound.ctx.currentTime; let most = 0;
  sound.loud = sound.loud.filter(([t]) => t > at - 1); for (const [t, v] of sound.loud) if (t > at - 0.6 && t < at + 0.15) most = Math.max(most, v);
  if (most < 0.004) return level > Math.max(0.02, (call.floor || 0) * 5);   // between two sentences
  const share = level / most;
  if (call.learned >= 6 && level > Math.max(0.025, (call.floor || 0) * 5, call.echo * 3 * most)) return true;
  call.learned++; call.echo = share > call.echo ? call.echo * 0.6 + share * 0.4 : Math.max(0.05, call.echo * 0.99 + share * 0.01);
  return false;
}
function ship(bits, now = false) {   // now: act on it at once, with no wait for more
  const all = new Int16Array(bits.reduce((n, b) => n + b.length, 0)); let at = 0; for (const b of bits) { all.set(b, at); at += b.length; }
  if (all.length < 6400) { call.mine = 0; if (pc.quick) link.note({ t: "hear", on: false }, true); return; }
  call.sent = Date.now(); const bytes = new Uint8Array(all.buffer), size = 120000;
  for (let i = 0; i < bytes.length; i += size) link.send(65, join([i + size >= bytes.length ? (pc.quick && !now ? 2 : 1) : 0], bytes.subarray(i, i + size)));
}
function callState() {
  const now = Date.now(), hot = call.talked && now - call.loudAt < 500, busy = talking(), rest = call.muted || (busy && !call.talked) || !inside, dead = now - call.frame > 2500;
  // Phones switch the microphone off now and then (another app's sound, a phone call, the screen locking): bring it back.
  if (dead && !document.hidden && !call.fixing) {
    call.fixing = true; unlock();
    setTimeout(async () => { try { if (call.on && Date.now() - call.frame > 2500) await microphone(); } catch (e) { /* tried again shortly */ } if (!call.on && call.stream) call.stream.getTracks().forEach(t => t.stop()); setTimeout(() => { call.fixing = false; }, 1500); }, 700);
  }
  const thinking = !busy && !call.talked && call.sent && now - call.sent < 25000, job = !$("stop").disabled;
  const waits = thinking && now - call.sent < 9000 ? "Thinking" : job ? "Working" : thinking ? "Still thinking" : "";
  $("call").className = rest && !busy || dead ? "rest" : busy && !call.talked ? "speaking" : hot ? "hot" : waits ? "thinking" : ""; show("skip", busy);
  if (prefs.hold && !call.holding) $("call").className = dead ? "rest" : busy ? "speaking" : waits ? "thinking" : "rest";
  $("callState").textContent = prefs.hold ? (!inside ? "Reconnecting" : call.holding ? "Listening" : busy ? "Speaking" : dead ? "Turning the microphone back on" : waits || "Hold to talk") : !inside ? "Reconnecting" : call.muted ? "Muted" : busy && !call.talked ? "Speaking" : dead ? "Turning the microphone back on" : hot ? "Hearing you" : call.talked ? "Take your time" : waits || "Listening";
  if (now - call.used > 120000 && !busy && $("stop").disabled) hang();
}
function hang() { if (!call.on) return; release(false); call.on = false; call.mine = 0; if (call.talked && pc.quick) link.note({ t: "hear", on: false }, true); clearInterval(call.timer); if (call.node) { call.node.onaudioprocess = null; call.node.disconnect(); } call.stream.getTracks().forEach(t => t.stop()); call.node = call.stream = null; quiet(); call.bits = []; show("call", false); $("talk").disabled = false; }

// ---- hold to talk, for noisy places: the microphone counts only while the button (or the space bar) is held down.
// Pressing stops Ace's voice at once; letting go sends what was said at once, with no waiting for a pause.
function held(heard, rate) {
  if (!call.holding || !link || link.closed) return;
  call.bits.push(shrink(heard, rate)); call.mine = Date.now() + 2600; call.used = Date.now();
  if (call.bits.reduce((n, b) => n + b.length, 0) > 16000 * 90) release();   // a button that stuck
}
function press() {
  if (!call.on || !prefs.hold || call.holding) return;
  unlock(); quiet(); Object.assign(call, { holding: true, bits: [], talked: false, was: false, muted: false, used: Date.now(), mine: Date.now() + 2600, sent: 0 });
  if (pc.quick && link) link.note({ t: "hear", on: true }, true);
  holdLook(); callState();
}
function release(send = true) {
  if (!call.holding) return;
  call.holding = false; call.mine = 0;
  const bits = call.bits; call.bits = [];
  if (send) ship(bits, true); else if (pc.quick && link) link.note({ t: "hear", on: false }, true);
  holdLook(); callState(); waited();
}
function holdLook() {
  const b = $("holdBtn"); show("holdBtn", prefs.hold); show("mute", !prefs.hold);
  b.classList.toggle("down", !!call.holding); b.textContent = call.holding ? "Let go to send" : "Hold to talk"; b.setAttribute("aria-pressed", !!call.holding);
}
function holding() {
  const b = $("holdBtn");
  b.onpointerdown = e => { if (e.button) return; e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (err) { /* a finger already gone */ } press(); };
  b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => release();
  b.oncontextmenu = e => e.preventDefault();   // a long press is talking, not a menu
  const space = e => e.code === "Space" && call.on && prefs.hold && !$("options").open && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
  addEventListener("keydown", e => { if (space(e)) { e.preventDefault(); if (!e.repeat) press(); } });
  addEventListener("keyup", e => { if (space(e)) { e.preventDefault(); release(); } });
  addEventListener("blur", () => release()); addEventListener("pagehide", () => release());
  document.addEventListener("visibilitychange", () => { if (document.hidden) release(); });
}

// ---- what is chosen on the PC: the voice, its speed, the language and the model. An older PC does not send this,
// and then the rows stay hidden.
const SPEEDS = { slow: "Slow", normal: "Normal", fast: "Fast", faster: "Faster" }, MODELS = { haiku: "Haiku", sonnet: "Sonnet", opus: "Opus" };
function choices(set) {
  pc.set = set || null; show("pcSet", !!set); if (!set) return;
  const fill = (id, list, chosen) => { $(id).replaceChildren(...list.map(([value, label]) => new Option(label, value))); $(id).value = chosen; };
  fill("setVoice", set.voices, set.voice); fill("setSpeed", set.speeds.map(s => [s, SPEEDS[s] || s]), set.speed);
  fill("setLanguage", set.languages, set.language); fill("setModel", set.models.map(m => [m, MODELS[m] || m]), set.model);
}

// ---- the clipboards of the phone and the PC. Each way is one tap, and nothing goes either way by itself.
const clip = { got: null };
function clipBox(title, text, button, done) {   // where the browser does not let the page at the clipboard: a box to paste into or copy from
  $("clipTitle").textContent = title; $("clipText").value = text; $("clipGo").textContent = button; $("clipBox").showModal(); $("clipText").focus(); if (text) $("clipText").select();
  $("clipGo").onclick = () => { $("clipBox").close(); done($("clipText").value); };
}
async function toPc() {
  const go = text => { if (!text.trim()) return line("There is no text on your phone's clipboard.", "step"); if (text.length > 20000) return line("That is too long to paste across (20,000 letters at most).", "step"); link.note({ t: "clip", text }); };
  let text; try { text = await navigator.clipboard.readText(); } catch (e) { return clipBox("Paste it here", "", "Send to PC", go); }
  go(text);
}
async function fromPc() {
  const wait = new Promise((yes, no) => { clip.got = yes; setTimeout(() => no(new Error("late")), 6000); link.note({ t: "clipget" }); });
  wait.catch(() => {});
  const copied = () => line("Copied from your PC.", "step"), byHand = async () => { const text = await wait.catch(() => ""); if (text) clipBox("From your PC", text, "Copy", t => { $("clipText").select(); (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(copied, () => { document.execCommand("copy"); copied(); }); }); };
  // An iPhone only allows this inside the tap itself, so it is handed the text as something still on its way.
  try { await navigator.clipboard.write([new ClipboardItem({ "text/plain": wait.then(t => { if (!t) throw new Error("none"); return new Blob([t], { type: "text/plain" }); }) })]); copied(); }
  catch (e) { await byHand(); }
  clip.got = null;
}

// ---- buttons
function working(on) { $("stop").textContent = "Stop the job"; $("stop").disabled = !on; if (!on) show("stuck", false); else typedAt = 0; doing(); }
const redo = () => { link.note({ t: "restart" }); show("stuck", false); $("options").close(); };
addEventListener("DOMContentLoaded", async () => {
  for (let i = 0; i < 5; i++) { const b = document.createElement("button"); b.type = "button"; b.className = "c" + i; b.setAttribute("aria-label", ["Clay", "Green", "Blue", "Violet", "Gold"][i]); b.onclick = () => { prefs.colour = i; save(); }; $("colours").append(b); }
  $("write").onsubmit = e => { e.preventDefault(); const t = $("text").value.trim(); if (t) { send(t); $("text").value = ""; } };
  $("talk").onclick = dial; $("hang").onclick = hang; $("mute").onclick = () => { call.muted = !call.muted; call.used = Date.now(); $("mute").textContent = call.muted ? "Unmute" : "Mute"; };
  $("stop").onclick = () => link.note({ t: "stop" }); $("redo").onclick = $("again").onclick = redo; $("wait").onclick = () => show("stuck", false); $("yes").onclick = () => { link.note({ t: "answer", yes: true }); show("asking", false); }; $("no").onclick = () => { link.note({ t: "answer", yes: false }); show("asking", false); };
  $("snap").onclick = () => $("pick").click(); $("pick").onchange = () => { photo($("pick").files[0]); $("pick").value = ""; }; $("buzz").onclick = () => buzzing(false);
  $("spot").onclick = e => { const b = e.target.closest("button"); if (!b || !spot) return; const [x, y] = spot, act = b.dataset.act; if (act === "off") return unmark(true); link.note({ t: "point", x, y, act }); unmark(); };
  $("skip").onclick = quiet; addEventListener("pointerdown", unlock); addEventListener("keydown", unlock); touchScreen(); floating();
  $("toPc").onclick = toPc; $("fromPc").onclick = fromPc; $("clipNo").onclick = () => $("clipBox").close();
  $("zoom").onclick = () => flip(); $("next").onclick = () => link.note({ t: "screen" });
  $("gear").onclick = () => { $("options").showModal(); if (pc.set && inside) link.note({ t: "set" }, true); };
  for (const [id, what] of [["setVoice", "voice"], ["setSpeed", "speed"], ["setLanguage", "language"], ["setModel", "model"]]) $(id).onchange = () => { link.note({ t: "set", [what]: $(id).value }); };
  $("hold").onchange = () => { release(false); prefs.hold = $("hold").checked; save(); if (call.on) { Object.assign(call, { bits: [], talked: false, muted: false, mine: 0 }); $("mute").textContent = "Mute"; if (pc.quick && link) link.note({ t: "hear", on: false }, true); holdLook(); } };
  holding(); $("done").onclick = () => $("options").close();
  $("me").oninput = () => { prefs.me = $("me").value.trim(); save(); }; $("aloud").onchange = () => { prefs.aloud = $("aloud").checked; save(); if (!prefs.aloud) quiet(); look(); }; $("saver").onchange = () => { prefs.saver = $("saver").checked; save(); look(); };
  $("forget").onclick = () => forget(); $("forget2").onclick = () => { $("options").close(); forget(); };
  document.addEventListener("visibilitychange", () => { if (!document.hidden && call.on) unlock(); if (!document.hidden && link) link.hurry(); look(); });
  addEventListener("online", () => link && link.hurry());
  dress();
  if (APPLE) document.querySelector("meta[name=viewport]").content += ", maximum-scale=1";   // or an iPhone zooms in on a box that is typed in, and stays so
  if (!APPLE) { const m = document.createElement("link"); m.rel = "manifest"; m.href = "app.webmanifest"; document.head.append(m); }
  addEventListener("beforeinstallprompt", e => { e.preventDefault(); toHome.ask = e; });
  $("toHome").onclick = toHome; $("homeDone").onclick = () => $("home").close(); $("home").onclose = () => history.replaceState(null, "", location.pathname);
  $("scan").onclick = scan;
  const code = /^#p=([\w-]{43})$/.exec(location.hash), icon = /^#h=([\w-]{43})$/.exec(location.hash);
  if (location.hash) history.replaceState(null, "", location.pathname);   // the key does not stay in the address bar
  if (code) return pair(b64(code[1]));
  const saved = await kept("readonly", s => s.get("pc")).catch(() => null);
  if (saved) { pc.name = saved.name; dress(); askPin(saved); } else if (icon && await adopt(b64(icon[1]))) return; else welcome(icon ? "This phone was disconnected from the PC." : "");
});
