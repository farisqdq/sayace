"use strict";
// Shows a notification that the PC sent, and opens Ace when it is tapped. Nothing else: no page is kept or changed here.
addEventListener("install", () => skipWaiting());
addEventListener("activate", e => e.waitUntil(clients.claim()));
addEventListener("push", e => {
  let n = {}; try { n = e.data.json(); } catch (x) { /* shown without words */ }
  e.waitUntil(registration.showNotification(n.title || "Ace", { body: n.text || "Open Ace to see.", icon: "icon.png", tag: n.tag || "ace", renotify: true }));
});
addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(open => open.length ? open[0].focus() : clients.openWindow("/")));
});
