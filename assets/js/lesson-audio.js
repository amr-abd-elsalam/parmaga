/* شريط الشرح المسجل: يشغّل مقطع الصفحة المعروضة، ويعرض موضعه، ويبدّل بين
   العربية والإنجليزية، وينتقل إلى الصفحة التالية عند انتهاء المقطع.
   الشريط يظهر فقط حين يوجد شرح مسجل للدرس: لا شرح ← لا شريط، والصفحة كما هي.
   الروابط كلها مطلقة (/audio/...) فتعمل من مسار الدرس تحت /courses/. */
(function () {
  'use strict';

  var bar = document.querySelector('[data-lesson-audio]');
  if (!bar) { return; }
  var base = bar.getAttribute('data-audio-base');
  if (!base) { return; }

  var playBtn = bar.querySelector('[data-audio-play]');
  var progress = bar.querySelector('[data-audio-progress]');
  var fill = bar.querySelector('[data-audio-fill]');
  var nowLabel = bar.querySelector('[data-audio-now]');
  var totalLabel = bar.querySelector('[data-audio-total]');
  var langBtns = bar.querySelectorAll('[data-audio-lang]');
  var status = bar.querySelector('[data-audio-status]');

  var index = { ar: [], en: [] };
  var lang = 'ar';
  var el = null;
  var page = 1;
  var frame = 0;

  function digits(value) {
    return String(value).replace(/[\u0660-\u0669]/g, function (d) {
      return String('\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'.indexOf(d));
    });
  }

  function pad(n) {
    return (n < 10 ? '0' : '') + n;
  }

  function clock(seconds) {
    if (!isFinite(seconds) || seconds < 0) { seconds = 0; }
    var total = Math.round(seconds);
    return pad(Math.floor(total / 60)) + ':' + pad(total % 60);
  }

  /* الصفحة المعروضة تُقرأ من قائمة الصفحات نفسها، فلا ربط بين ملفين. */
  function currentPage() {
    var select = document.querySelector('[data-viewer-jump]');
    if (select && select.value) {
      var value = parseInt(digits(select.value), 10);
      if (value > 0) { return value; }
    }
    var list = document.querySelectorAll('[data-lesson-pages] .lesson-page');
    for (var i = 0; i < list.length; i += 1) {
      if (list[i].getAttribute('data-current') === 'true') { return i + 1; }
    }
    return page;
  }

  /* أسماء المقاطع بثلاثة أرقام: page-001-ar.mp3. */
  function clipUrl(pageNumber) {
    var number = String(pageNumber);
    while (number.length < 3) { number = '0' + number; }
    return base + 'page-' + number + '-' + lang + '.mp3';
  }

  function hasClip(pageNumber) {
    return index[lang] && index[lang].indexOf(pageNumber) !== -1;
  }

  function paint() {
    if (!el) { return; }
    var duration = el.duration;
    var position = el.currentTime;
    var pct = (isFinite(duration) && duration > 0) ? Math.min(position / duration, 1) : 0;
    if (fill) { fill.style.inlineSize = (pct * 100) + '%'; }
    if (progress) { progress.setAttribute('aria-valuenow', String(Math.round(pct * 100))); }
    if (nowLabel) { nowLabel.textContent = clock(position); }
    if (totalLabel) { totalLabel.textContent = clock(duration); }
  }

  function loop() {
    paint();
    if (el && !el.paused && !el.ended) { frame = window.requestAnimationFrame(loop); }
  }

  function stopLoop() {
    if (frame) { window.cancelAnimationFrame(frame); frame = 0; }
  }

  function setPlaying(on) {
    if (playBtn) {
      playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      playBtn.setAttribute('aria-label', on ? 'إيقاف مؤقت' : 'تشغيل الشرح المسجل');
      playBtn.textContent = on ? '\u23F8' : '\u25B6';
    }
  }

  function note(text) {
    if (!status) { return; }
    status.textContent = text || '';
    status.hidden = !text;
  }

  function load(pageNumber) {
    page = pageNumber;
    stopLoop();
    if (!el) { return; }
    if (!hasClip(pageNumber)) {
      el.removeAttribute('src');
      el.load();
      setPlaying(false);
      paint();
      note('لا يوجد شرح مسجل لهذه الصفحة');
      return;
    }
    note('');
    el.src = clipUrl(pageNumber);
    el.load();
    paint();
  }

  function play() {
    if (!el) { return; }
    var pageNumber = currentPage();
    if (pageNumber !== page) { load(pageNumber); }
    if (!hasClip(pageNumber)) { return; }
    var attempt = el.play();
    if (attempt && attempt.catch) {
      attempt.catch(function () {
        setPlaying(false);
        note('تعذّر تشغيل الشرح على هذا الجهاز');
      });
    }
  }

  function toggle() {
    if (!el) { return; }
    if (el.paused) { play(); }
    else { el.pause(); }
  }

  /* اتباع الصفحة: يُحمّل مقطعها، ويواصل التشغيل إن كان يعمل أو إن كان
     الانتقال من نهاية مقطع. صفحة بلا شرح تُنظّف المقطع وتُعلن السبب. */
  var advancing = false;

  function follow(pageNumber, force) {
    var wasPlaying = !!force || advancing || (el && !el.paused);
    load(pageNumber);
    if (wasPlaying && hasClip(pageNumber)) { play(); }
  }

  function nextPage() {
    var next = document.querySelector('[data-viewer-next]');
    if (next && !next.disabled) { next.click(); return true; }
    return false;
  }

  /* الزر العائم يقيس الشريط بنفسه؛ هذا الحدث يعيد القياس في اللحظة التي
     يظهر فيها الشريط فقط. */
  function announceBar() {
    if (!bar || bar.hidden) { return; }
    try { document.dispatchEvent(new window.Event('pg:audio-bar')); } catch (err) { /* بلا حدث */ }
  }

  function build() {
    el = document.createElement('audio');
    el.preload = 'none';
    el.hidden = true;
    el.setAttribute('data-lesson-audio-el', '');
    el.addEventListener('play', function () { setPlaying(true); loop(); });
    el.addEventListener('pause', function () { setPlaying(false); stopLoop(); paint(); });
    el.addEventListener('timeupdate', paint);
    el.addEventListener('loadedmetadata', paint);
    el.addEventListener('error', function () { setPlaying(false); note('تعذّر تحميل الشرح'); });
    el.addEventListener('ended', function () {
      setPlaying(false);
      stopLoop();
      paint();
      /* نهاية المقطع: الصفحة التالية إن وُجد شرح لها، وإلا يتوقّف بهدوء.
         الانتقال نفسه يعلن الصفحة الجديدة، فالتشغيل المتصل يبدأ من هناك. */
      var pageNumber = page + 1;
      if (!hasClip(pageNumber)) { return; }
      advancing = true;
      nextPage();
      advancing = false;
    });
    document.body.appendChild(el);

    if (playBtn) { playBtn.addEventListener('click', toggle); }
    for (var i = 0; i < langBtns.length; i += 1) {
      langBtns[i].addEventListener('click', function (evt) {
        var chosen = evt.currentTarget.getAttribute('data-audio-lang');
        if (!chosen || chosen === lang) { return; }
        var wasPlaying = el && !el.paused;
        lang = chosen;
        for (var j = 0; j < langBtns.length; j += 1) {
          langBtns[j].setAttribute('aria-pressed', langBtns[j].getAttribute('data-audio-lang') === lang ? 'true' : 'false');
        }
        load(currentPage());
        if (wasPlaying) { play(); }
      });
    }

    /* تبديل الصفحة من العارض (زر أو قائمة أو نهاية مقطع) يبدّل المقطع:
       الصفحة التي عليها الطالب هي التي تُسمع، بلغتها المختارة. */
    document.addEventListener('pg:viewer-page', function (evt) {
      var wanted = evt && evt.detail ? parseInt(evt.detail.page, 10) : 0;
      if (!wanted || wanted === page) { return; }
      follow(wanted);
    });

    /* الارتفاع يُقاس على الشريط السفلي نفسه: الشريط يقف فوقه تمامًا. */
    var chrome = document.querySelector('[data-viewer-controls]') ||
      document.querySelector('.lesson-viewer-controls') || document.querySelector('.viewer-bar');
    if (chrome) {
      var top = chrome.getBoundingClientRect().top;
      bar.style.insetBlockEnd = Math.max(0, Math.round(window.innerHeight - top)) + 'px';
    }
    bar.hidden = false;
    /* ارتفاع شريط الأدوات يتغيّر بعد ظهوره، والشريط يقف عليه تمامًا. */
    if (window.ResizeObserver) {
      new window.ResizeObserver(function () {
        if (!chrome) { return; }
        var top = chrome.getBoundingClientRect().top;
        bar.style.insetBlockEnd = Math.max(0, Math.round(window.innerHeight - top)) + 'px';
      }).observe(chrome);
    }
    /* الشريط يعلن ارتفاعه كمتغيّر، فيقف زر الصعود فوقه لا تحته: الزر يُوضع
       من ارتفاع شريط الأدوات وحده، والشريط يظهر بعد جلب الفهرس. */
    announceBar();
    window.addEventListener('resize', announceBar);
    load(currentPage());
    paint();
  }

  fetch(base + 'manifest.json', { credentials: 'same-origin' }).then(function (response) {
    if (!response.ok) { return null; }
    return response.json();
  }).then(function (data) {
    if (!data) { return; }
    index.ar = Array.isArray(data.ar) ? data.ar.map(Number) : [];
    index.en = Array.isArray(data.en) ? data.en.map(Number) : [];
    if (!index.ar.length && !index.en.length) { return; }
    if (!index.ar.length) { lang = 'en'; }
    build();
  }).catch(function () { /* لا شرح: لا شريط، ولا خطأ في الصفحة */ });
}());
