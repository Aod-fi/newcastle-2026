// Offline-Betrieb: Seite zuerst aus dem Netz, ohne Empfang aus dem Speicher. Schriften werden dauerhaft gespeichert.
const NAME = "newcastle-15";
const DATEIEN = ["./", "manifest.webmanifest", "icons/icon-192.png", "karte/netz.js", "karte/relief.webp", "karte/ufer.webp", "karte/sat.webp", "karte/mini.webp",
  "fotos/bier.jpg", "fotos/blackbutt-reserve.jpg", "fotos/bogey-hole.jpg", "fotos/cafe.jpg", "fotos/caves-beach.jpg", "fotos/fort-scratchley.jpg", "fotos/glenrock-lagune.jpg", "fotos/glenrock.jpg", "fotos/hunter-valley-gardens.jpg", "fotos/k-bier.jpg", "fotos/k-blackbutt-reserve.jpg", "fotos/k-bogey-hole.jpg", "fotos/k-caves-beach.jpg", "fotos/k-fort-scratchley.jpg", "fotos/k-glenrock-lagune.jpg", "fotos/k-glenrock.jpg", "fotos/k-hunter-valley-gardens.jpg", "fotos/k-king-edward-park.jpg", "fotos/k-maitland-regional-art-gallery.jpg", "fotos/k-merewether-beach.jpg", "fotos/k-merewether-ocean-baths.jpg", "fotos/k-newcastle-art-gallery.jpg", "fotos/k-newcastle-beach.jpg", "fotos/k-newcastle-memorial-walk.jpg", "fotos/k-newcastle-museum.jpg", "fotos/k-newcastle-ocean-baths.jpg", "fotos/k-nobbys-beach.jpg", "fotos/k-nobbys-lighthouse.jpg", "fotos/k-redhead-beach.jpg", "fotos/k-shoal-bay.jpg", "fotos/k-stockton-duenen.jpg", "fotos/k-strzelecki-lookout.jpg", "fotos/k-tomaree-head.jpg", "fotos/k-warners-bay.jpg", "fotos/k-wein.jpg", "fotos/k-zenith-beach.jpg", "fotos/king-edward-park.jpg", "fotos/maitland-regional-art-gallery.jpg", "fotos/merewether-beach.jpg", "fotos/merewether-ocean-baths.jpg", "fotos/newcastle-art-gallery.jpg", "fotos/newcastle-beach.jpg", "fotos/newcastle-memorial-walk.jpg", "fotos/newcastle-museum.jpg", "fotos/newcastle-ocean-baths.jpg", "fotos/nobbys-beach.jpg", "fotos/nobbys-lighthouse.jpg", "fotos/redhead-beach.jpg", "fotos/shoal-bay.jpg", "fotos/stockton-duenen.jpg", "fotos/strzelecki-lookout.jpg", "fotos/titel.jpg", "fotos/tomaree-head.jpg", "fotos/warners-bay.jpg", "fotos/wein.jpg", "fotos/zenith-beach.jpg"];
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(NAME).then(c => c.addAll(DATEIEN))); });
self.addEventListener("activate", e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith("newcastle-") && n !== NAME).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  if (u.origin === location.origin) {
    const key = e.request.mode === "navigate" ? "./" : e.request;
    e.respondWith(fetch(e.request).then(r => {
      if (r.ok) { const k = r.clone(); e.waitUntil(caches.open(NAME).then(c => c.put(key, k))); }
      return r;
    }).catch(() => caches.match(key)));
  } else if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) {
    e.respondWith(caches.match(e.request).then(m => m || fetch(e.request).then(r => {
      const k = r.clone(); e.waitUntil(caches.open(NAME).then(c => c.put(e.request, k)));
      return r;
    })));
  }
});
