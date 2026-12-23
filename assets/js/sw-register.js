/* ==========================================================================
   PARMAGA — تسجيل Service Worker — المرحلة الأولى: بلا واجهة.
   (نسخة مُصلَّحة: تعالج تسعة عيوب مقيسة على الإصدار 73d3f64b)

   - يسجّل العامل بعد load، فلا يزاحم الصفحة على الشبكة، ويطلب منه ألا
     يستعمل كاش المتصفح في فحص التحديث (updateViaCache: 'none').
   - في صفحة درس: يجمع ملفات الدرس كاملة — الصور، والسرد بالعربية
     والإنجليزية بالصيغة التي يشغّلها الجهاز فعلًا (m4a أو mp3)، وفهرس
     السرد، وخطَّي الزمن — ويبعثها للعامل. فبلا فهرس السرد وخطوط الزمن
     يُخزَّن الصوت ويبقى الدرس صامتًا بلا اتصال.
   - يطلب تخزينًا دائمًا (persist) ويسأل عن المساحة قبل سحب 11 م.ب، فلا
     يمضي في تنزيل ينتهي بحصة ممتلئة في منتصفه.
   - عند وصول بناء جديد: العامل الجديد ينشط فورًا، وهذه الصفحة تُعاد
     تحميلها مرة واحدة، فلا تبقى صفحة على خليط من قديم وجديد.
   - مفتاح الإيقاف: window.parmagaUnregisterWorker() — يلغي التسجيل ويمسح
     الكاشات كلها ثم يعيد تحميل الصفحة. موثَّق في ADR-0033.
   ========================================================================== */
(function () {
  'use strict';
  if (!('serviceWorker' in navigator)) { return; }

  /* مفتاح الإيقاف: راية دائمة تمنع التسجيل حتى تُرفع. */
  var OFF_KEY = 'pg-sw-off';
  var MIN_FREE_BYTES = 20 * 1024 * 1024;
  var reloading = false;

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

  /* الصيغة التي يشغّلها الجهاز فعلًا: النموذج في lesson-viewer.js يسأل
     السؤال نفسه، ولو خزّنّا m4a لجهاز لا يفهمه لبقي بلا سرد بلا اتصال. */
  function audioExtension() {
    try {
      var probe = document.createElement('audio');
      if (probe.canPlayType && probe.canPlayType('audio/mp4; codecs="mp4a.40.2"')) {
        return '.m4a';
      }
    } catch (e) { /* تجاهل */ }
    return '.mp3';
  }

  function requestPersistence() {
    if (!navigator.storage || !navigator.storage.persist) { return; }
    try { navigator.storage.persist().catch(function () {}); } catch (e) { /* تجاهل */ }
  }

  function hasRoom(callback) {
    if (!navigator.storage || !navigator.storage.estimate) { callback(true); return; }
    navigator.storage.estimate().then(function (estimate) {
      var free = (estimate.quota || 0) - (estimate.usage || 0);
      callback(free > MIN_FREE_BYTES);
    }).catch(function () { callback(true); });
  }

  function prefetchLessonAudio() {
    var holder = document.querySelector('[data-audio-base]');
    if (!holder) { return; }
    var base = holder.getAttribute('data-audio-base');
    if (!base) { return; }
    var version = holder.getAttribute('data-audio-version');
    var query = version ? '?v=' + version : '';
    var ext = audioExtension();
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
          add(base + 'page-' + page + '-' + lang + ext + query);
        });
      });
      /* فهرس السرد وخطّا الزمن: بلا الأول لا يبدأ السرد أصلًا بلا اتصال،
         وبلا الثانيين يسقط تزامن القلم مع الصوت. */
      add(base + 'manifest.json' + query);
      add(base + 'timeline-ar.json' + query);
      add(base + 'timeline-en.json' + query);
      /* صفحة الدرس نفسها، فتُفتح بلا اتصال من أول زيارة. */
      add(location.pathname);
      if (!urls.length) { return; }
      hasRoom(function (room) {
        if (!room) { return; }
        navigator.serviceWorker.ready.then(function (reg) {
          var target = reg.active || navigator.serviceWorker.controller;
          if (target) { target.postMessage({ type: 'prefetch-audio', lesson: base, urls: urls }); }
        });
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

  /* الصفحة المفتوحة عبر النشر: العامل الجديد يسلّم التحكم، فتُعاد التحميل
     مرة واحدة. ولا يُعاد التحميل في أول زيارة (لم يكن هناك متحكم أصلًا). */
  var hadController = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', function () {
    if (!hadController || reloading) { return; }
    reloading = true;
    location.reload();
  });

  window.addEventListener('load', function () {
    if (off()) { return; }
    requestPersistence();
    navigator.serviceWorker.register(workerUrl(), { scope: '/', updateViaCache: 'none' })
      .then(function () {
        if (document.body && document.body.classList.contains('page-lesson')) {
          prefetchLessonAudio();
        }
      }).catch(function () {});
  });
}());
