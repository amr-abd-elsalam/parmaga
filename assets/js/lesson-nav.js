/* التنقل بين الدروس: سهمان في الشريط أعلى الدرس، واسم الدرس بينهما يُلمس
   فيفتح لوحة «الدروس». الروابط كلها روابط HTML أصلية تعمل وحدها بلا هذا
   الملف؛ الملف يضيف فتح اللوحة وإغلاقها وحدها. */
(function () {
  'use strict';

  var trigger = document.querySelector('[data-lesson-picker]');
  var dialog = document.querySelector('[data-lesson-picker-dialog]');
  var closeBtn = document.querySelector('[data-lesson-picker-close]');

  function setExpanded(on) {
    var all = document.querySelectorAll('[data-lesson-picker]');
    for (var i = 0; i < all.length; i += 1) {
      all[i].setAttribute('aria-expanded', on ? 'true' : 'false');
    }
  }

  function open() {
    if (!dialog || dialog.hasAttribute('open')) { return; }
    if (typeof dialog.showModal === 'function') { dialog.showModal(); }
    else { dialog.setAttribute('open', 'open'); }
    setExpanded(true);
    /* الصفحة الحالية معلَّمة بـaria-current، فتُفتح اللوحة عندها لا عند أول درس. */
    var current = dialog.querySelector('[aria-current="page"] a[href]') || dialog.querySelector('a[href]');
    if (current) { try { current.focus(); } catch (err) { /* بلا تركيز */ } }
  }

  function close() {
    if (!dialog || !dialog.hasAttribute('open')) { return; }
    if (typeof dialog.close === 'function') { dialog.close(); }
    else { dialog.removeAttribute('open'); }
  }

  if (trigger) {
    trigger.addEventListener('click', function (evt) {
      evt.preventDefault();
      open();
    });
  }
  if (closeBtn) { closeBtn.addEventListener('click', close); }
  if (dialog) {
    /* النقر خارج اللوحة يصل إلى عنصر الـdialog نفسه، فيُغلق بها. */
    dialog.addEventListener('click', function (evt) { if (evt.target === dialog) { close(); } });
    dialog.addEventListener('close', function () { setExpanded(false); });
  }

  /* وضع العرض: العارض يعلّم قائمة الصفحات بـdata-viewer-active، والشريط يخرج
     من الشاشة معه فلا يزاحم الصفحة المركّبة ولا شريط الأدوات. */
  var list = document.querySelector('[data-lesson-pages]');
  var body = document.body;
  function paintStage() {
    if (!list || !body) { return; }
    if (list.getAttribute('data-viewer-active') === 'true') { body.setAttribute('data-lesson-stage', 'on'); }
    else { body.removeAttribute('data-lesson-stage'); }
  }
  if (list && window.MutationObserver) {
    new window.MutationObserver(paintStage).observe(list, { attributes: true, attributeFilter: ['data-viewer-active'] });
  }
  paintStage();
}());
