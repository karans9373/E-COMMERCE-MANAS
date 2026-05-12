self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open("velora-shell-v1").then((cache) =>
      cache.addAll(["/", "/index.html", "/manifest.webmanifest", "/logo.svg"]),
    ),
  );
});

self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request)),
  );
});
