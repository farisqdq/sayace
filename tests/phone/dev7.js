// the relay plus the static page on one local port, as Vercel serves them; records what passes through
const http=require("http"),fs=require("fs"),path=require("path"),P="/home/user/sayace/portal",Q="/opt/ace-rig/e55/portal";
const relay=require(P+"/api/ws.js"); const T={".html":"text/html",".js":"text/javascript",".css":"text/css",".svg":"image/svg+xml",".png":"image/png",".webmanifest":"application/manifest+json"};
const csp=JSON.parse(fs.readFileSync(P+"/vercel.json")).headers[0].headers;
const h=relay.listeners("request")[0]; relay.removeAllListeners("request");
relay.on("request",(q,r)=>{ if(q.url.startsWith("/api/")) return h(q,r); const f=q.url==="/jsqr.js"?"/opt/ace-rig/jsqr/package/dist/jsQR.js":path.join(Q,"public",q.url==="/"?"index.html":q.url.split("?")[0]); for(const x of csp) r.setHeader(x.key,x.value.replace("wss:","wss: ws:")); try{ r.setHeader("content-type",T[path.extname(f)]); r.end(fs.readFileSync(f)); }catch(e){ r.statusCode=404; r.end(); } });
relay.on("connection",s=>s.on("data",d=>fs.appendFileSync("/opt/ace-rig/seven/wire.bin",d)));
relay.listen(+process.env.PORT||8790);
