/* ==========================================================================
   PARMAGA — تسجيل Service Worker — المرحلة الأولى: بلا واجهة.

   - يسجّل العامل بعد load، فلا يزاحم الصفحة على الشبكة.
   - في صفحة درس: يطلب قائمة ملفات السرد بالعربية والإنجليزية ويبعثها للعامل
     ليخزّنها كاملة، فيعمل الدرس بلا اتصال بنفس جودته.
   - مفتاح الإيقاف: window.parmagaUnregisterWorker() — يلغي التسجيل ويمسح
     الكاشات كلها ثم يعيد تحميل الصفحة. موثَّق في ADR-0033.
   ========================================================================== */
(function () {
  'use strict';
  if (!('serviceWorker' in navigator)) { return; }

  /* مفتاح الإيقاف: راية دائمة تمنع التسجيل حتى تُرفع. فلو شُحن عامل سيّئ،
     يكفي أن يُنفّذ أحدهم parmagaUnregisterWorker() مرة واحدة من الـconsole:
     تُلغى التسجيلات وتُمسح الكاشات وتُرفع الراية، فلا يعود العامل مع إعادة
     التحميل. وللعودة: parmagaEnableWorker(). */
  var OFF_KEY = 'pg-sw-off';
  function off() {
    try { return window.localStorage.getItem(OFF_KEY) === '1'; } catch (e) { return false; }
  }

  window.parmagaEnableWorker = function () {
    try { window.localStorage.removeItem(OFF_KEY); } catch (e) {}
    location.reload();
  };

  window.parmagaUnregisterWorker = function () {
    try { window.localStorage.setItem(OFF_KEY, '1'); } catch (e) {}
    var done = function () {
      if (window.caches && caches.keys) {
        caches.keys().then(function (keys) {
          return Promise.all(keys.map(function (key) { return caches.delete(key); }));
        }).then(function () { location.reload(); });
      } else { location.reload(); }
    };
    navigator.serviceWorker.getRegistrations().then(function (regs) {
      return Promise.all(regs.map(function (reg) { return reg.unregister(); }));
    }).then(done).catch(done);
  };

  function prefetchLessonAudio() {
    var holder = document.querySelector('[data-audio-base]');
    if (!holder) { return; }
    var base = holder.getAttribute('data-audio-base');
    if (!base) { return; }
    var version = holder.getAttribute('data-audio-version');
    var query = version ? '?v=' + version : '';
    fetch(base + 'manifest.json').then(function (r) { return r.json(); }).then(function (data) {
      var urls = [];
      var seen = {};
      function add(url) { if (!seen[url]) { seen[url] = 1; urls.push(url); } }
      /* صور الصفحات كلها: الصفحة تُحمَّل بالتمرير، فلا يُترك منها ملف للشبكة. */
      var images = document.querySelectorAll('[data-page-image]');
      for (var i = 0; i < images.length; i += 1) {
        var src = images[i].getAttribute('src');
        if (src) { add(src); }
      }
      /* السرد بالعربية والإنجليزية كاملًا، لا ما شُغّل وحده. */
      ['ar', 'en'].forEach(function (lang) {
        (data[lang] || []).forEach(function (n) {
          var page = String(n);
          while (page.length < 3) { page = '0' + page; }
          add(base + 'page-' + page + '-' + lang + '.m4a' + query);
        });
      });
      /* صفحة الدرس نفسها، فتُفتح بلا اتصال من أول زيارة. */
      add(location.pathname);
      if (!urls.length) { return; }
      navigator.serviceWorker.ready.then(function (reg) {
        var target = reg.active || navigator.serviceWorker.controller;
        if (target) { target.postMessage({ type: 'prefetch-audio', lesson: base, urls: urls }); }
      });
    }).catch(function () {});
  }

  /* العنوان يحمل بصمة البناء: الصفحة لا تُخزَّن على الحافة، و/sw.js يُخزَّن
     أربع ساعات، فبلا البصمة يبقى العامل القديم يخدم الزائر بعد النشر. وتبقى
     /sw.js بلا بصمة، فيستطيع عامل قديم مسجَّل عليها أن يحدّث نفسه ويسلّم. */
  function workerUrl() {
    var el = document.currentScript || document.querySelector('script[data-sw-build]');
    var build = el && el.getAttribute('data-sw-build');
    if (build && /^[0-9a-f]{8}$/.test(build) && build !== '00000000') {
      return '/sw.js?v=' + build;
    }
    return '/sw.js';
  }

  window.addEventListener('load', function () {
    if (off()) { return; }
    /* updateViaCache: 'none' — المتصفح لا يسأل كاش HTTP عن ملف العامل أبدًا.
       والبصمة في العنوان تعالج ما لا يصلحه هذا الخيار: نسخة قديمة على حافة
       Cloudflare. الاثنان معًا: الطلب يذهب إلى الشبكة، والعنوان جديد لكل نشر. */
    navigator.serviceWorker.register(workerUrl(), { scope: '/', updateViaCache: 'none' }).then(function () {
      if (document.body && document.body.classList.contains('page-lesson')) {
        prefetchLessonAudio();
      }
    }).catch(function () {});
  });
}());
