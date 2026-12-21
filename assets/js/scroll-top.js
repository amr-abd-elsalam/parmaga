/* زر الصعود إلى أعلى الصفحة: يظهر بعد 400px من التمرير، وحلقته تقيس ما
   قُرئ من الدرس (نصف قطر 23)، ونقرته تعود إلى الأعلى بسلاسة.
   لا شيء يعتمد عليه: بلا هذا الملف يبقى زرًا مخفيًا ولا يتغيّر شيء في الدرس. */
(function () {
  'use strict';

  var btn = document.querySelector('[data-scroll-top]');
  if (!btn) { return; }

  var RADIUS = 23;
  var CIRCUMFERENCE = 2 * Math.PI * RADIUS;
  var SHOW_AFTER = 400;
  var waiting = false;

  /* الحلقة والسهم يُبنيان هنا لا في الصفحة: الصفحات المنشورة لا تحمل <svg>
     ساكنًا، فالصفحة كلها صور ونص. الشكل نفسه: قرص 52px وحلقة نصف قطرها 23
     بسماكة 3، وسهم chevron في الوسط. */
  var NS = 'http://www.w3.org/2000/svg';
  function svgEl(name, attrs) {
    var node = document.createElementNS(NS, name);
    for (var key in attrs) {
      if (Object.prototype.hasOwnProperty.call(attrs, key)) { node.setAttribute(key, attrs[key]); }
    }
    return node;
  }

  var ring = svgEl('svg', {
    'class': 'pg-top__ring', viewBox: '0 0 52 52', width: '52', height: '52',
    'aria-hidden': 'true', focusable: 'false'
  });
  ring.appendChild(svgEl('circle', { 'class': 'pg-top__track', cx: '26', cy: '26', r: '23' }));
  var progress = svgEl('circle', {
    'class': 'pg-top__progress', cx: '26', cy: '26', r: '23',
    'stroke-dasharray': String(CIRCUMFERENCE), 'stroke-dashoffset': String(CIRCUMFERENCE)
  });
  ring.appendChild(progress);

  var icon = document.createElement('span');
  icon.className = 'pg-top__icon';
  icon.setAttribute('aria-hidden', 'true');
  var chevron = svgEl('svg', { viewBox: '0 0 16 16', width: '16', height: '16', fill: 'currentColor', focusable: 'false' });
  chevron.appendChild(svgEl('path', {
    'fill-rule': 'evenodd',
    d: 'M7.646 4.646a.5.5 0 0 1 .708 0l6 6a.5.5 0 0 1-.708.708L8 5.707l-5.646 5.647a.5.5 0 0 1-.708-.708l6-6z'
  }));
  icon.appendChild(chevron);

  btn.appendChild(ring);
  btn.appendChild(icon);

  /* الموضع يُقاس على أعلى شريط ثابت في أسفل الصفحة: شريط الشرح إن ظهر،
     وإلا شريط الأدوات. قياس الحدّ العلوي لا جمع ارتفاع محفوظ، فيبقى صحيحًا
     مهما تغيّر ارتفاع الشريطين أو التفّ سطر اللغات. */
  function place() {
    /* الحاوية الخارجية أولًا: الشريط الداخلي أقصر منها، والزر يجب أن يعلو
       كل ما هو ثابت في الأسفل لا صفًّا واحدًا منه. */
    var chrome = document.querySelector('[data-viewer-controls]') ||
      document.querySelector('.lesson-viewer-controls') || document.querySelector('.viewer-bar');
    if (!chrome) { return; }
    var anchor = chrome;
    var audio = document.querySelector('.lesson-audio');
    if (audio && !audio.hidden) {
      var audioTop = audio.getBoundingClientRect().top;
      if (audioTop > 0 && audioTop < chrome.getBoundingClientRect().top) { anchor = audio; }
    }
    var offset = Math.max(0, Math.round(window.innerHeight - anchor.getBoundingClientRect().top + 20));
    btn.style.insetBlockEnd = offset + 'px';
  }

  function paint() {
    waiting = false;
    var y = window.scrollY || window.pageYOffset || 0;
    if (y > SHOW_AFTER) { btn.classList.add('is-visible'); }
    else { btn.classList.remove('is-visible'); }
    if (!progress) { return; }
    var doc = document.documentElement;
    var scrollable = doc.scrollHeight - window.innerHeight;
    var pct = scrollable > 0 ? Math.min(Math.max(y / scrollable, 0), 1) : 0;
    progress.setAttribute('stroke-dashoffset', String(CIRCUMFERENCE * (1 - pct)));
  }

  function onScroll() {
    if (waiting) { return; }
    waiting = true;
    window.requestAnimationFrame(paint);
  }

  btn.addEventListener('click', function () {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    /* الزر يختفي بعد العودة، فلا يُترك التركيز عليه: ينتقل إلى عنوان الدرس
       في أعلى الصفحة، وهو المكان الذي وصل إليه القارئ. */
    var head = document.querySelector('.page-lesson h1');
    if (head) {
      head.setAttribute('tabindex', '-1');
      try { head.focus({ preventScroll: true }); } catch (err) { try { head.focus(); } catch (err2) { /* بلا تركيز */ } }
    }
  });

  window.addEventListener('scroll', onScroll, { passive: true });
  document.addEventListener('pg:audio-bar', place);
  /* ارتفاع الشريط يتغيّر بعد ظهوره (التفاف سطر اللغات، ثم تحميل الخط)،
     فيُعاد القياس مع كل تغيّر في صندوقه لا عند ظهوره وحده. */
  if (window.ResizeObserver) {
    var observer = new window.ResizeObserver(place);
    var audioBar = document.querySelector('.lesson-audio');
    if (audioBar) { observer.observe(audioBar); }
    /* شريط الأدوات نفسه يتغيّر ارتفاعه مع الخط والمحتوى، والزر يقف عليه. */
    var chromeBar = document.querySelector('[data-viewer-controls]') ||
      document.querySelector('.lesson-viewer-controls') || document.querySelector('.viewer-bar');
    if (chromeBar) { observer.observe(chromeBar); }
  }
  /* الخط يُحمَّل بعد أول رسم فيتغيّر ارتفاع الشريط معه؛ نافذة الخطوط تعلن
     انتهاء ذلك، فتُعاد الإزاحة مرة أخيرة بعده. */
  if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
    document.fonts.ready.then(place);
  }
  window.addEventListener('resize', place);
  window.addEventListener('orientationchange', place);
  place();
  paint();
}());
