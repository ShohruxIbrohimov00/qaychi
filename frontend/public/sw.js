/* MKB TXK Jurnali — service worker (PWA).
 *
 * XAVFSIZLIK QOIDASI: /api/ va /admin/ so'rovlari HECH QACHON keshlanmaydi (token, shaxsiy ma'lumot, topshiriqlar).
 * Keshda faqat dastur "qobig'i" bo'ladi: sahifa HTML lari, JS/CSS, rasmlar, shriftlar.
 *
 *  - /_next/static/*   — cache-first (fayl nomida xesh bor, o'zgarmaydi)
 *  - sahifalar (HTML)  — network-first: internet/server bo'lsa DOIM yangi versiya, bo'lmasa keshdagisi, u ham
 *                        bo'lmasa /offline/ sahifasi
 *  - boshqa statik     — stale-while-revalidate (ikon, rasm, manifest)
 *
 * __BUILD_ID__ har build da almashtiriladi (scripts/stamp-sw.mjs) — brauzer yangi versiyani shu orqali biladi.
 */
const VERSION = "__BUILD_ID__";
const SHELL = `txk-shell-${VERSION}`;
const STATIC = "txk-static";          // xeshli fayllar — versiyalararo umumiy
const MAX_STATIC = 400;
const OFFLINE_URL = "/offline/";
const PRECACHE = [
  "/", OFFLINE_URL, "/login/", "/manifest.webmanifest",
  "/icons/icon-192.png", "/icons/icon-512.png", "/txn.png",
];

const NEVER = (url) =>
  url.pathname.startsWith("/api/") || url.pathname.startsWith("/admin") || url.pathname.startsWith("/uploads/");

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(SHELL);
    for (const u of PRECACHE) {
      try {
        const res = await fetch(u, { cache: "no-cache" });
        if (res.ok) await cache.put(u, res.clone());
        // Sahifalar (oflayn, login, bosh) o'z JS/CSS lari bilan ishlashi uchun ularni ham oldindan olamiz
        if (u.endsWith("/") && res.ok) {
          const html = await res.text();
          const assets = [...html.matchAll(/(?:src|href)="(\/_next\/static\/[^"]+)"/g)].map((m) => m[1]);
          const st = await caches.open(STATIC);
          await Promise.all(assets.map((a) => st.add(a).catch(() => {})));
        }
      } catch (_) { /* tarmoq yo'q — keyinroq to'ladi */ }
    }
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k.startsWith("txk-shell-") && k !== SHELL).map((k) => caches.delete(k)));
    await trim(STATIC, MAX_STATIC);
    await self.clients.claim();
  })());
});

// Sahifadagi "Yangilash" tugmasi
self.addEventListener("message", (event) => {
  if (event.data === "SKIP_WAITING") self.skipWaiting();
});

async function trim(name, max) {
  const cache = await caches.open(name);
  const keys = await cache.keys();
  for (let i = 0; i < keys.length - max; i++) await cache.delete(keys[i]);
}

function offlineFallbackHtml() {
  return new Response(
    `<!doctype html><html lang="uz"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aloqa yo'q</title><body style="font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;display:grid;place-items:center;min-height:100vh;margin:0">
<div style="text-align:center;padding:24px"><h2>Server bilan aloqa yo'q</h2><p>Tarmoqni tekshirib, qayta urinib ko'ring.</p>
<button onclick="location.reload()" style="padding:10px 18px;border-radius:10px;border:0;background:#2563eb;color:#fff;font-weight:700">Qayta urinish</button></div></body></html>`,
    { status: 503, headers: { "Content-Type": "text/html; charset=utf-8" } }
  );
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || NEVER(url)) return;   // brauzerning odatiy yo'li
  // Next.js ichki navigatsiya so'rovlari (?_rsc=...) — har safar boshqacha, keshlanmaydi
  if (url.searchParams.has("_rsc")) return;

  // 1) Xeshli statik fayllar
  if (url.pathname.startsWith("/_next/static/")) {
    event.respondWith((async () => {
      const cache = await caches.open(STATIC);
      const hit = await cache.match(req);
      if (hit) return hit;
      const res = await fetch(req);
      if (res.ok) cache.put(req, res.clone());
      return res;
    })());
    return;
  }

  // 2) Sahifalar: network-first
  if (req.mode === "navigate") {
    event.respondWith((async () => {
      const cache = await caches.open(SHELL);
      try {
        const res = await fetch(req);
        if (res.ok && res.type === "basic") cache.put(req, res.clone());
        return res;
      } catch (_) {
        return (await cache.match(req, { ignoreSearch: true }))
          || (await cache.match(OFFLINE_URL))
          || offlineFallbackHtml();
      }
    })());
    return;
  }

  // 3) Boshqa statik (ikon, rasm, manifest, RSC .txt): stale-while-revalidate
  event.respondWith((async () => {
    const cache = await caches.open(SHELL);
    const hit = await cache.match(req);
    const net = fetch(req).then((res) => {
      if (res.ok && res.type === "basic") cache.put(req, res.clone());
      return res;
    }).catch(() => hit);
    return hit || net;
  })());
});
