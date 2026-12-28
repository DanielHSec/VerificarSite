// ASSETS contains only SHA-256 hashes of public files and is injected at build time.
const scope = self.registration.scope;
const prefix = "verificarsite:" + scope + ":";
const cacheName = prefix + VERSION;
const lazy = ["static/catalog.js", "static/jsqr.min.js"];
function local(path) {
  return new URL(path, scope).href;
}
async function asset(path) {
  const cache = await caches.open(cacheName);
  const url = local(path);
  const hit = await cache.match(url);
  if (hit) return hit;
  const res = await fetch(url, {
    cache: "no-store",
    credentials: "omit",
    redirect: "error",
    referrerPolicy: "no-referrer",
    integrity: ASSETS[path],
  });
  if (!res.ok) throw Error("Unavailable");
  await cache.put(url, res.clone());
  return res;
}
self.addEventListener("install", (e) => {
  e.waitUntil(
    Promise.all(
      Object.keys(ASSETS)
        .filter((k) => !lazy.includes(k))
        .map(asset),
    ),
  );
});
self.addEventListener("activate", (e) =>
  e.waitUntil(
    (async () => {
      for (const key of await caches.keys())
        if (key.startsWith(prefix) && key !== cacheName)
          await caches.delete(key);
      await self.clients.claim();
    })(),
  ),
);
// Do not persist the post body, or create URLs/requests containing its values.
async function accept(req) {
  const bad = () => new Response(null, { status: 400 });
  if (
    !req.headers
      .get("content-type")
      ?.toLowerCase()
      .startsWith("multipart/form-data;") ||
    !req.body
  )
    return bad();
  const reader = req.body.getReader(),
    chunks = [];
  let size = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > 140000) {
      await reader.cancel();
      return bad();
    }
    chunks.push(value);
  }
  const form = await new Response(new Blob(chunks), {
    headers: { "Content-Type": req.headers.get("content-type") },
  }).formData();
  const fields = ["text", "url", "title"].map((key) => form.get(key) || "");
  if (fields.some((x) => typeof x !== "string")) return bad();
  const [text, url, title] = fields;
  const value =
    Array.from(new Set([text, url].filter(Boolean))).join("\n") || title;
  if (!value || value.length > 32000) return bad();
  const bytes = new TextEncoder().encode(value);
  let encoded = "";
  for (const b of bytes) encoded += String.fromCharCode(b);
  const page = await (await caches.open(cacheName)).match(local("index.html"));
  if (!page) return bad();
  const html = (await page.text()).replace(
    "</head>",
    '<meta name="incoming" content="' + btoa(encoded) + '"></head>',
  );
  return new Response(html, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "Referrer-Policy": "no-referrer",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") {
    e.respondWith(
      req.method === "POST" && req.url === local("receive")
        ? accept(req).catch(() => new Response(null, { status: 400 }))
        : new Response(null, { status: 405 }),
    );
    return;
  }
  if (!req.url.startsWith(scope)) return;
  let path = req.url.slice(scope.length);
  if (!path || path.endsWith("/")) path += "index.html";
  if (Object.hasOwn(ASSETS, path)) e.respondWith(asset(path));
});

// Ensure that a script loaded before activation is also in this cache version.
self.addEventListener("message", (event) => {
  if (
    event.data !== "prepare" ||
    !event.source?.url?.startsWith(scope) ||
    !event.ports[0]
  )
    return;
  event.waitUntil(
    Promise.all(lazy.map(asset)).then(
      () => event.ports[0].postMessage(true),
      () => event.ports[0].postMessage(false),
    ),
  );
});
