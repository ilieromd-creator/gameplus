const CACHE_NAME = 'gameplus-v2';
const OFFLINE_URL = '/offline';
const ASSETS = [
  '/',
  OFFLINE_URL,
  '/static/css/style.css',
  '/static/css/mobile.css',
  '/static/js/main.js',
  '/static/icon-512.png',
  '/static/img/gameplus_logo.png'
];

// Instalare Service Worker
self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(ASSETS);
    })
  );
});

// Activare Service Worker
self.addEventListener('activate', (event) => {
  event.waitUntil(clients.claim());
  event.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
      );
    })
  );
});

// Interceptare cereri - Network First (cu fallback la cache)
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        // Opțional, actualizăm cache-ul
        if (event.request.url.startsWith(self.location.origin) && !event.request.url.includes('/api/')) {
            const resClone = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, resClone));
        }
        return response;
      })
      .catch(async () => {
        const cache = await caches.open(CACHE_NAME);
        const cachedResponse = await cache.match(event.request);
        if (cachedResponse) {
          return cachedResponse;
        }
        if (event.request.mode === 'navigate') {
          return cache.match(OFFLINE_URL);
        }
      })
  );
});
