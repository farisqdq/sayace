// A stand-in for @vercel/blob, in memory, with etags, for the tests.
const Module = require("module");
const crypto = require("crypto");
const store = new Map();
const faults = { get: null, put: null, weak: false, hang: false, puts: 0, gets: 0, beforePut: null };
class BlobError extends Error {}
class BlobPreconditionFailedError extends BlobError { constructor() { super("Vercel Blob: Precondition failed: ETag mismatch."); } }
const tick = () => new Promise(done => setTimeout(done, Math.random() * 5));
const fake = {
  BlobError, BlobPreconditionFailedError,
  async get(name, o) {
    if (o.access !== "private" || o.useCache !== false) throw new Error("wrong options for get");
    faults.gets++; await tick();
    if (faults.get) throw faults.get;
    const found = store.get(name);
    if (!found) return null;
    return { statusCode: 200, stream: new Response(found.body).body, blob: { etag: (faults.weak ? "W/" : "") + found.etag } };
  },
  async put(name, body, o) {
    if (o.access !== "private" || o.contentType !== "application/json") throw new Error("wrong options for put");
    faults.puts++; await tick();
    if (faults.put) throw faults.put;
    // a service that is down: the real package goes on retrying until the caller's signal ends it
    if (faults.hang) await new Promise((done, fail) => o.abortSignal && o.abortSignal.addEventListener("abort", () => fail(o.abortSignal.reason)));
    if (faults.beforePut) faults.beforePut();
    const found = store.get(name);
    if (found && !o.allowOverwrite) throw new BlobError("Vercel Blob: This blob already exists, use allowOverwrite: true");
    if (o.ifMatch && (!found || found.etag !== o.ifMatch)) throw new BlobPreconditionFailedError();
    store.set(name, { body, etag: '"' + crypto.randomBytes(8).toString("hex") + '"' });
    return {};
  },
};
const load = Module._load;
Module._load = function (request, ...rest) { return request === "@vercel/blob" ? fake : load.call(this, request, ...rest); };
module.exports = { store, faults };
