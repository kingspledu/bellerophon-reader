const CACHE_NAME = 'bellerophon-offline-v1';

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));

// Proper HTTP 206 Partial Content Range support for cached MP3 files
async function handleRangeRequest(request, cachedResponse) {
  const rangeHeader = request.headers.get('range');
  if (!rangeHeader) return cachedResponse;
  const buf = await cachedResponse.arrayBuffer();
  const total = buf.byteLength;
  const m = rangeHeader.match(/bytes=(\d*)-(\d*)/);
  if (!m) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${total}` } });
  const start = m[1] ? parseInt(m[1], 10) : 0;
  const end = m[2] ? Math.min(parseInt(m[2], 10), total - 1) : total - 1;
  if (start >= total || start > end) {
    return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${total}` } });
  }
  const sliced = buf.slice(start, end + 1);
  return new Response(sliced, {
    status: 206,
    statusText: 'Partial Content',
    headers: {
      'Content-Type': cachedResponse.headers.get('Content-Type') || 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${total}`,
      'Content-Length': String(sliced.byteLength),
      'Accept-Ranges': 'bytes',
    },
  });
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(req, { ignoreVary: true });
    if (cached) {
      if (req.headers.has('range')) return handleRangeRequest(req, cached);
      return cached;
    }
    try {
      return await fetch(req);
    } catch (e) {
      return new Response('Offline', { status: 503 });
    }
  })());
});
