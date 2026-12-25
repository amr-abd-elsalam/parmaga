/* ==========================================================================
   PARMAGA — Service Worker — المرحلة الأولى: بلا واجهة ولا زر ولا شارة.
   (نسخة مُصلَّحة: تعالج تسعة عيوب مقيسة على الإصدار 73d3f64b)

   ما يضمنه:
   1. درس زاره الطالب يعمل بلا اتصال بنفس جودة الاتصال: صفحاته وصورها
      وصوته بالعربية والإنجليزية، وخطّه، وزرّ اللغة، وتنقّل الصفحات،
      وفهرس السرد وخطوط الزمن (فبلا الأول الدرس صامت والصوت على الجهاز).
   2. النشر يُلتقط في الزيارة التالية: كل صفحة تُطلب من الشبكة أولًا بمهلة
      قصيرة، والمخزَّن بديل عند الانقطاع أو عند تجاوز المهلة.
   3. الصوت ينجو من النشر: كاش القشرة يحمل بصمة البناء ويُمسح عند التنشيط،
      وكاش المحتوى (الصوت والصور والـJSON) لا يُمسح أبدًا.
   4. طلب Range على صوت مخزَّن يُردّ 206 مع Content-Range وAccept-Ranges،
      فالقفز داخل المقطع يعمل ولا يعيد التحميل من أوله.
   5. التخزين محدود: سقف 60 م.ب للمحتوى، يُخرج أقدم درس أولًا، والفهرس
      يُكتب مع كل ملف فلا يضيع حساب ما نزل عند انقطاع منتصف الطريق.
   6. التركيب يفشل بصوت عالٍ: إن تعذّر جلب القشرة الحرجة لا يُركَّب عامل
      فارغ يمسح كاشًا سليمًا.
   7. مفتاح إيقاف موثَّق ودائم: parmagaUnregisterWorker() من الـconsole
      يرفع راية تمنع التسجيل، ويلغي التسجيلات ويمسح الكاشات.
      (docs/decisions/ADR-0033-service-worker.md)

   8. القرار والقياسات في docs/decisions/ADR-0033-service-worker.md.
      وأول تنشيط لهذه النسخة يحذف كاشات النظام القديم المدمجة
      (parmaga-<hash>) مرة واحدة، فمن نزّل دروسًا به يفقدها مرة واحدة
      ويعود إليه الدرس بزيارته؛ لا مسار ترحيل، وهذا مقصود ومعلن.

   9. صورة الإعلان في الرئيسة تعمل بلا اتصال: مقاساتها الثلاثة WebP
      محمّلة مسبقًا في القشرة، وwebp داخل STATIC_RE فيُخزَّن أي webp
      يُطلب لاحقًا. وبايتاتها داخل بصمة البناء، فتبديل الصورة يُنشئ
      قشرة جديدة ويصل إلى الطالب. (ADR-0033 ملحق 1)

   ما لا يفعله: لا يخزّن نطاقًا آخر، ولا يلمس غير GET، ولا يعرض شيئًا.
   ========================================================================== */
'use strict';

var BUILD = 'ef33d9d2';
var PRECACHE = ["/",
  "/courses/programming-ai-baccalaureate-2/",
  "/courses/programming-ai-baccalaureate-2/term-1/",
  "/assets/css/parmaga.css?v=08cb89bc",
  "/assets/js/lesson-board.js?v=c7ccad25",
  "/assets/js/lesson-nav.js?v=ea1c5c43",
  "/assets/js/lesson-viewer.js?v=9c5c4a65",
  "/assets/js/pwa-install.js?v=72f01225",
  "/assets/js/scroll-top.js?v=d1235c8e",
  "/assets/js/sw-register.js?v=68883538",
  "/assets/fonts/Cairo-400.woff2",
  "/assets/fonts/Cairo-700.woff2",
  "/assets/images/fav32.png",
  "/assets/images/fav192.png",
  "/assets/images/fav512.png",
  "/manifest.webmanifest",
  "/assets/images/amr-abdelsalam-ad-768.webp",
  "/assets/images/amr-abdelsalam-ad-1080.webp",
  "/assets/images/amr-abdelsalam-ad-1536.webp"];
/* الحرجة: إن سقط أحدها فالتركيب يفشل ولا يُنشأ عامل بقشرة فارغة. */
var CRITICAL = ["/", "/offline.html", "/assets/css/parmaga.css?v=08cb89bc"];

var SHELL_CACHE = 'parmaga-shell-' + BUILD;
var CONTENT_CACHE = 'parmaga-content-v1';
var OFFLINE_URL = '/offline.html';
var AUDIO_RE = /\.(m4a|mp3)$/i;
var STATIC_RE = /\.(svg|css|js|woff2|png|ico|webmanifest|webp|json)$/i;
var NAV_TIMEOUT_MS = 3000;
var AUDIO_CAP = 60 * 1024 * 1024;          /* سقف محتوى الطالب على الجهاز */
var AUDIO_INDEX_URL = '/__audio-index__';
var CONTENT_PREFIX = '/assets/lessons/';   /* ما يُحسب ويُقشّ */

/* ---------------------------------------------------------------- install */

self.addEventListener('install', function (event) {
  event.waitUntil((async function () {
    var cache = await caches.open(SHELL_CACHE);
    var i;
    /* القشرة الحرجة أولًا وبالتتابع: فشل واحد يُفشل التركيب (بصوت عالٍ). */
    for (i = 0; i < CRITICAL.length; i += 1) {
      var criticalRequest = new Request(CRITICAL[i], { cache: 'reload' });
      var criticalResponse = await fetch(criticalRequest);
      if (!criticalResponse || !criticalResponse.ok) {
        throw new Error('precache-critical-failed: ' + CRITICAL[i]);
      }
      await cache.put(criticalRequest, criticalResponse);
    }
    var rest = PRECACHE.filter(function (url) { return CRITICAL.indexOf(url) === -1; });
    await Promise.allSettled(rest.map(function (url) {
      return cache.add(new Request(url, { cache: 'reload' }));
    }));
    /* لا عامل ينتظر: التنشيط فورًا، والصفحة تُعاد تحميلها مرة واحدة عبر
       controllerchange في sw-register.js، فلا تبقى صفحة على خليط. */
    await self.skipWaiting();
  }()));
});

self.addEventListener('activate', function (event) {
  event.waitUntil((async function () {
    var keys = await caches.keys();
    await Promise.all(keys.filter(function (key) {
      if (key === SHELL_CACHE || key === CONTENT_CACHE) { return false; }
      /* قشرة بناء سابق، وكاشات النظام القديم المدمجة (parmaga-<hash>). */
      return key.indexOf('parmaga-shell-') === 0 || /^parmaga-[0-9a-f]{8}$/.test(key);
    }).map(function (key) { return caches.delete(key); }));
    await caches.open(CONTENT_CACHE);
    await self.clients.claim();
  }()));
});

/* ------------------------------------------------------------------ caches */

function shellCache() { return caches.open(SHELL_CACHE); }
function contentCache() { return caches.open(CONTENT_CACHE); }

async function matchExact(cacheName, request) {
  var cache = await caches.open(cacheName);
  return (await cache.match(request)) || null;
}

/* المخزَّن الصوري: مطابقة تامة أولًا. وإن كان الطلب بلا استعلام (مثل رابط
   CSS في offline.html) يُقبل أي نسخة منه؛ أما طلب يحمل ?v= فلا يُقبل إلا
   مطابقًا، وإلا خُدمت نسخة قديمة أبدًا. */
async function matchStatic(request) {
  var hit = await matchExact(SHELL_CACHE, request) || await matchExact(CONTENT_CACHE, request);
  if (hit) { return hit; }
  var url = new URL(request.url);
  if (url.search) { return null; }
  var shell = await shellCache();
  hit = await shell.match(request, { ignoreSearch: true });
  if (hit) { return hit; }
  var content = await contentCache();
  return (await content.match(request, { ignoreSearch: true })) || null;
}

async function matchNavigation(request) {
  var content = await contentCache();
  var hit = await content.match(request, { ignoreSearch: true });
  if (hit) { return hit; }
  var shell = await shellCache();
  return (await shell.match(request, { ignoreSearch: true })) || null;
}

async function putQuietly(cacheName, request, response) {
  try {
    var cache = await caches.open(cacheName);
    await cache.put(request, response);
  } catch (e) { /* حصة ممتلئة أو استجابة غير قابلة للتخزين: لا تُسقط الطلب */ }
}

/* ------------------------------------------------------------------ ranges */

function unsatisfiable(size) {
  return new Response(null, {
    status: 416,
    statusText: 'Range Not Satisfiable',
    headers: { 'content-range': 'bytes */' + size, 'accept-ranges': 'bytes' }
  });
}

function withAcceptRanges(response) {
  if (response.headers.get('accept-ranges') === 'bytes') { return response; }
  var headers = new Headers(response.headers);
  headers.set('accept-ranges', 'bytes');
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers: headers
  });
}

/* طلب Range على مقطع مخزَّن: نبني 206 من الشريحة، لا نرسل الملف كاملًا 200.
   Safari هو المتصفح الذي يعاقب على الخطأ هنا: بلا 206 لا قفز داخل المقطع. */
async function rangedFromCached(request, cached) {
  var range = request.headers.get('range');
  if (!range) { return withAcceptRanges(cached); }
  var match = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!match) { return withAcceptRanges(cached); }
  var blob = await cached.blob();
  var size = blob.size;
  var start;
  var end;
  if (match[1] === '') {
    var suffix = parseInt(match[2], 10);
    if (!isFinite(suffix) || suffix <= 0) { return unsatisfiable(size); }
    start = Math.max(0, size - suffix);
    end = size - 1;
  } else {
    start = parseInt(match[1], 10);
    end = match[2] === '' ? size - 1 : Math.min(parseInt(match[2], 10), size - 1);
  }
  if (!isFinite(start) || !isFinite(end) || start > end || start >= size) {
    return unsatisfiable(size);
  }
  var headers = new Headers();
  headers.set('content-type', cached.headers.get('content-type') || 'audio/mp4');
  headers.set('content-length', String(end - start + 1));
  headers.set('content-range', 'bytes ' + start + '-' + end + '/' + size);
  headers.set('accept-ranges', 'bytes');
  var etag = cached.headers.get('etag');
  if (etag) { headers.set('etag', etag); }
  return new Response(blob.slice(start, end + 1), {
    status: 206,
    statusText: 'Partial Content',
    headers: headers
  });
}

/* ------------------------------------------------------------------ index */

var indexChain = Promise.resolve();

/* قفل واحد: قراءة-تعديل-كتابة على الفهرس لا تتشابك بين تبويبين. */
function withIndex(fn) {
  var run = indexChain.then(function () { return fn(); });
  indexChain = run.then(function () {}, function () {});
  return run;
}

async function readIndex() {
  var cache = await contentCache();
  var hit = await cache.match(AUDIO_INDEX_URL);
  if (!hit) { return { v: 1, lessons: {} }; }
  try {
    var parsed = JSON.parse(await hit.text());
    if (!parsed || typeof parsed !== 'object' || !parsed.lessons) { return { v: 1, lessons: {} }; }
    return parsed;
  } catch (e) { return { v: 1, lessons: {} }; }
}

async function writeIndex(index) {
  var cache = await contentCache();
  await cache.put(AUDIO_INDEX_URL, new Response(JSON.stringify(index), {
    headers: { 'content-type': 'application/json' }
  }));
}

/* كل ما يُقارن أو يُخزَّن بعنوان مطلق: مفاتيح الكاش مطلقة، وقوائم
   التسجيل في الصفحة تبدأ من الجذر، فالمقارنة النصية بينهما تحذف كل شيء. */
function absUrl(url) {
  try { return new URL(url, self.location.href).href; } catch (e) { return url; }
}

function totalTracked(index) {
  var sum = 0;
  Object.keys(index.lessons).forEach(function (key) {
    sum += index.lessons[key].bytes || 0;
  });
  return sum;
}

/* يُخرج أقدم الدروس حتى ينزل المجموع مع الحجم القادم تحت السقف. */
async function evict(index, incomingBytes) {
  var keys = Object.keys(index.lessons);
  keys.sort(function (a, b) { return index.lessons[a].at - index.lessons[b].at; });
  var cache = await contentCache();
  while (keys.length && totalTracked(index) + incomingBytes > AUDIO_CAP) {
    var oldest = keys.shift();
    var entry = index.lessons[oldest];
    for (var i = 0; i < entry.keys.length; i += 1) { await cache.delete(absUrl(entry.keys[i])); }
    delete index.lessons[oldest];
  }
}

/* يكنس ما نزل في منتصف الطريق قبل أن يُكتب حسابه في الفهرس. */
async function sweep(index, keep) {
  var tracked = {};
  Object.keys(index.lessons).forEach(function (key) {
    (index.lessons[key].keys || []).forEach(function (url) { tracked[absUrl(url)] = 1; });
  });
  keep.forEach(function (url) { tracked[absUrl(url)] = 1; });
  var cache = await contentCache();
  var keys = await cache.keys();
  for (var i = 0; i < keys.length; i += 1) {
    var url = keys[i].url;
    if (url.indexOf(CONTENT_PREFIX) === -1) { continue; }
    if (tracked[url]) { continue; }
    await cache.delete(keys[i]);
  }
}

async function prefetchLesson(lesson, urls) {
  return withIndex(async function () {
    var cache = await contentCache();
    var list = urls.map(absUrl);
    var index = await readIndex();
    var previous = index.lessons[lesson];
    var keep = list.slice();
    if (previous && previous.keys) { keep = keep.concat(previous.keys); }
    var entry = { keys: [], bytes: 0, at: Date.now() };
    index.lessons[lesson] = entry;
    /* ما نزل في زيارة سابقة لهذا الدرس يبقى: الكنس لا يمس ما في قائمة الاحتفاظ. */
    await sweep(index, keep);
    var i;
    for (i = 0; i < list.length; i += 1) {
      var url = list[i];
      var cached = await cache.match(url);
      if (cached) {
        var known = parseInt(cached.headers.get('content-length') || '0', 10);
        if (!known) { try { known = (await cached.clone().blob()).size; } catch (e) { known = 0; } }
        entry.keys.push(url);
        entry.bytes += known;
        continue;
      }
      try {
        var isDoc = new URL(url).pathname.indexOf('/courses/') === 0 && !/\.[a-z0-9]+(\?|$)/i.test(url);
        var request = isDoc ? new Request(url, { mode: 'same-origin' }) : new Request(url, { cache: 'no-store' });
        var response = await fetch(request);
        if (!response || response.status !== 200) { continue; }
        var size = (await response.clone().blob()).size;
        if (totalTracked(index) + size > AUDIO_CAP) { await evict(index, size); }
        await cache.put(url, response);
        entry.keys.push(url);
        entry.bytes += size;
        /* الفهرس يُكتب مع كل ملف: انقطاع بعد عشرين ملفًا لا يُضيّع حسابها. */
        await writeIndex(index);
      } catch (e) { /* ملف واحد فشل لا يُسقط الباقي */ }
    }
    await writeIndex(index);
    return { lesson: lesson, files: entry.keys.length, bytes: entry.bytes };
  });
}

/* --------------------------------------------------------------- messages */

self.addEventListener('message', function (event) {
  var data = event.data || {};
  if (data.type === 'prefetch-audio' && Array.isArray(data.urls)) {
    event.waitUntil(prefetchLesson(data.lesson || 'lesson', data.urls));
  }
  if (data.type === 'unregister-and-clear') {
    event.waitUntil((async function () {
      var keys = await caches.keys();
      await Promise.all(keys.map(function (key) { return caches.delete(key); }));
      await self.registration.unregister();
      var clients = await self.clients.matchAll({ type: 'window' });
      clients.forEach(function (client) { client.navigate(client.url); });
    }()));
  }
});

/* ------------------------------------------------------------------- fetch */

function timeoutAfter(ms) {
  return new Promise(function (resolve, reject) {
    setTimeout(function () { reject(new Error('sw-navigation-timeout')); }, ms);
  });
}

/* التنقل: الشبكة أولًا بمهلة ثلاث ثوانٍ، والمخزَّن عند الانقطاع أو التجاوز.
   الشبكة البطيئة لا تُجلس الطالب أمام صفحة فارغة، والرد المتأخر يُخزَّن
   في الخلفية كي يُصيب الزيارة التالية. */
async function networkFirst(request) {
  var cached = await matchNavigation(request);
  var response = null;
  try {
    response = await Promise.race([fetch(request), timeoutAfter(NAV_TIMEOUT_MS)]);
  } catch (e) {
    if (cached) { return cached; }
    var offline = await matchStatic(new Request(OFFLINE_URL));
    if (offline) { return offline; }
    return new Response('<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">'
      + '<title>بلا اتصال</title><p>لا اتصال الآن، وهذه الصفحة لم تُفتح على جهازك من قبل.</p></html>', {
      status: 503,
      headers: { 'content-type': 'text/html; charset=utf-8' }
    });
  }
  if (response && response.ok) {
    putQuietly(CONTENT_CACHE, request, response.clone());
  }
  return response;
}

async function cacheFirst(request) {
  var cached = await matchStatic(request);
  if (cached) { return cached; }
  var response = await fetch(request);
  /* 206 لا يُخزَّن أبدًا؛ نمرّره كما هو ونترك التخزين لطلب كامل لاحق. */
  if (response && response.status === 200) {
    putQuietly(CONTENT_CACHE, request, response.clone());
  }
  return response;
}

async function audioFirst(request) {
  var cached = await matchStatic(request);
  if (cached) { return rangedFromCached(request, cached); }
  var response = await fetch(request);
  if (response && response.status === 200) {
    putQuietly(CONTENT_CACHE, request, response.clone());
  }
  return response;
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') { return; }
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) { return; }
  if (url.pathname === AUDIO_INDEX_URL) { return; }

  if (request.mode === 'navigate') { event.respondWith(networkFirst(request)); return; }
  if (AUDIO_RE.test(url.pathname)) { event.respondWith(audioFirst(request)); return; }
  if (STATIC_RE.test(url.pathname)) { event.respondWith(cacheFirst(request)); }
});
