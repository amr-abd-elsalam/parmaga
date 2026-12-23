/* ==========================================================================
   PARMAGA — Service Worker — المرحلة الأولى: بلا واجهة ولا زر ولا شارة.

   ما يضمنه:
   1. درس زاره الطالب يعمل بلا اتصال بنفس جودة الاتصال: صفحاته وصورها
      وصوته بالعربية والإنجليزية، وخطّه، وزرّ اللغة، وتنقّل الصفحات.
   2. النشر يُلتقط في الزيارة التالية: كل صفحة تُطلب من الشبكة أولًا،
      والمخزَّن بديل عند الانقطاع فقط. وإعادة التحميل القسرية لا ترى كاشًا.
   3. التخزين محدود: صوت الدرس يُخزَّن كاملًا عند زيارته، والكاش يُقصّ عند
      السقف بإخراج أقدم درس أولًا.
   4. مفتاح إيقاف موثَّق ودائم: parmagaUnregisterWorker() من الـconsole يرفع
      راية تمنع التسجيل، ويلغي التسجيلات ويمسح الكاشات، فلا يعود العامل مع
      إعادة التحميل. والعودة بـparmagaEnableWorker().
      (docs/decisions/ADR-0033-service-worker.md)

   ما لا يفعله: لا يخزّن نطاقًا آخر، ولا يلمس غير GET، ولا يعرض شيئًا.
   ========================================================================== */
'use strict';

var BUILD = '625085b5';
var PRECACHE = ["/",
  "/courses/programming-ai-baccalaureate-2/",
  "/courses/programming-ai-baccalaureate-2/term-1/",
  "/assets/css/parmaga.css?v=08cb89bc",
  "/assets/js/lesson-board.js?v=c7ccad25",
  "/assets/js/lesson-nav.js?v=ea1c5c43",
  "/assets/js/lesson-viewer.js?v=9c5c4a65",
  "/assets/js/pwa-install.js?v=72f01225",
  "/assets/js/scroll-top.js?v=d1235c8e",
  "/assets/js/sw-register.js?v=f9d09e5d",
  "/assets/fonts/Cairo-400.woff2",
  "/assets/fonts/Cairo-700.woff2",
  "/assets/images/fav32.png",
  "/assets/images/fav192.png",
  "/assets/images/fav512.png",
  "/manifest.webmanifest"];
var CACHE = 'parmaga-' + BUILD;
var OFFLINE_URL = '/offline.html';
var AUDIO_RE = /\.(m4a|mp3)$/i;
var STATIC_RE = /\.(svg|css|js|woff2|png|ico|webmanifest)$/i;
var AUDIO_CAP = 60 * 1024 * 1024;          /* سقف صوت الطالب على الجهاز */
var AUDIO_INDEX_URL = '/__audio-index__';

self.addEventListener('install', function (event) {
  event.waitUntil((async function () {
    /* skipWaiting: العامل الجديد يستلم النطاق فورًا بدل أن ينتظر إغلاق كل
       صفحة. بلا هذا يبقى القديم يخدم الصفحات المفتوحة، وكاشه لا يُمسح، وهو
       ما قاسه اختبار البنائين: بعد النشر بقي التسجيل على البصمة القديمة. */
    try { await self.skipWaiting(); } catch (e) {}
    var cache = await caches.open(CACHE);
    await Promise.allSettled(PRECACHE.map(function (url) {
      return cache.add(new Request(url, { cache: 'reload' }));
    }));
    try { await cache.add(new Request(OFFLINE_URL, { cache: 'reload' })); } catch (e) {}
  }()));
});

self.addEventListener('activate', function (event) {
  event.waitUntil((async function () {
    var keys = await caches.keys();
    await Promise.all(keys.filter(function (key) {
      return key.indexOf('parmaga-') === 0 && key !== CACHE;
    }).map(function (key) { return caches.delete(key); }));
    await self.clients.claim();
  }()));
});

async function audioIndex(cache) {
  var hit = await cache.match(AUDIO_INDEX_URL);
  if (!hit) { return { lessons: {} }; }
  try { return JSON.parse(await hit.text()); } catch (e) { return { lessons: {} }; }
}

async function saveIndex(cache, index) {
  await cache.put(AUDIO_INDEX_URL, new Response(JSON.stringify(index), {
    headers: { 'content-type': 'application/json' }
  }));
}

function totalAudio(index) {
  var sum = 0;
  Object.keys(index.lessons).forEach(function (k) { sum += index.lessons[k].bytes || 0; });
  return sum;
}

/* السقف: يُخرج أقدم الدروس حتى ينزل المجموع تحته، ثم يحذف ملفاتها. */
async function enforceCap(cache, index, incomingBytes) {
  var keys = Object.keys(index.lessons);
  keys.sort(function (a, b) { return index.lessons[a].at - index.lessons[b].at; });
  while (keys.length && totalAudio(index) + incomingBytes > AUDIO_CAP) {
    var oldest = keys.shift();
    var entry = index.lessons[oldest];
    for (var i = 0; i < entry.keys.length; i += 1) { await cache.delete(entry.keys[i]); }
    delete index.lessons[oldest];
  }
}

async function prefetchLesson(lesson, urls) {
  var cache = await caches.open(CACHE);
  var index = await audioIndex(cache);
  var entry = { keys: [], bytes: 0, at: Date.now() };
  var pending = urls.slice();
  var bytes = 0;
  /* الحجم أولًا من الشبكة عبر HEAD-like: نطلب ونقرأ content-length */
  for (var i = 0; i < pending.length; i += 1) {
    var url = pending[i];
    var cached = await cache.match(url);
    if (cached) {
      var len = parseInt(cached.headers.get('content-length') || '0', 10);
      entry.keys.push(url); bytes += len;
      continue;
    }
  }
  await enforceCap(cache, index, 0);
  for (var j = 0; j < pending.length; j += 1) {
    var u = pending[j];
    if (entry.keys.indexOf(u) !== -1) { continue; }
    try {
      var isDoc = /^\/courses\//.test(u) && !/\.[a-z0-9]+(\?|$)/i.test(u);
      var response = await fetch(new Request(u, isDoc ? { mode: 'same-origin' } : { cache: 'no-store' }));
      if (!response.ok) { continue; }
      var blob = await response.clone().blob();
      bytes += blob.size;
      if (totalAudio(index) + bytes > AUDIO_CAP) { await enforceCap(cache, index, bytes); }
      await cache.put(u, response);
      entry.keys.push(u);
    } catch (e) { /* ملف واحد فشل لا يُسقط الباقي */ }
  }
  entry.bytes = bytes;
  index.lessons[lesson] = entry;
  await saveIndex(cache, index);
  return { lesson: lesson, files: entry.keys.length, bytes: bytes };
}

self.addEventListener('message', function (event) {
  var data = event.data || {};
  if (data.type === 'prefetch-audio' && Array.isArray(data.urls)) {
    event.waitUntil(prefetchLesson(data.lesson || 'lesson', data.urls));
  }
  if (data.type === 'unregister-and-clear') {
    event.waitUntil((async function () {
      var keys = await caches.keys();
      await Promise.all(keys.map(function (k) { return caches.delete(k); }));
      await self.registration.unregister();
      var clients = await self.clients.matchAll({ type: 'window' });
      clients.forEach(function (client) { client.navigate(client.url); });
    }()));
  }
});

/* التنقل: الشبكة أولًا، والمخزَّن بديل عند الانقطاع. فلا صفحة قديمة تُخدَم
   لزائر متصل، وإعادة التحميل القسرية لا تجد كاشًا يُخالفها. */
async function networkFirst(request) {
  var cache = await caches.open(CACHE);
  try {
    var response = await fetch(request);
    if (response && response.ok) { cache.put(request, response.clone()); }
    return response;
  } catch (e) {
    var cached = await cache.match(request, { ignoreSearch: true });
    if (cached) { return cached; }
    var offline = await cache.match(OFFLINE_URL);
    return offline || new Response('', { status: 503, statusText: 'offline' });
  }
}

async function cacheFirst(request) {
  var cache = await caches.open(CACHE);
  var cached = await cache.match(request);
  if (cached) { return cached; }
  var response = await fetch(request);
  if (response && response.ok) { cache.put(request, response.clone()); }
  return response;
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') { return; }
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) { return; }
  if (url.pathname === AUDIO_INDEX_URL) { return; }

  if (request.mode === 'navigate') { event.respondWith(networkFirst(request)); return; }
  if (AUDIO_RE.test(url.pathname)) { event.respondWith(cacheFirst(request)); return; }
  if (STATIC_RE.test(url.pathname)) { event.respondWith(cacheFirst(request)); }
});
