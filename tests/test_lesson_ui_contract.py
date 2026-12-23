"""Parmaga — عقود واجهة الدرس للمرحلة 7.1 وفق ADR-0012.

هذه اختبارات ساكنة: تقرأ المصادر المنشورة وتتحقق من العقود القابلة للقياس
بلا متصفح وبلا شبكة. البنود الزمنية والتركيزية والبصرية تُتحقق في V2
متصفحيًا، ولا يزعم هذا الملف تغطيتها. وكل ما لم يُقَس هنا ولا هناك يبقى
Unknown صراحة بنص قسم Verification من ADR-0012.

ولا يمسّ هذا الملف الاختبارات الـ61 القائمة في tests/test_verify_lesson.py،
ولا يعدّل أي أصل، ولا يكتب شيئًا على القرص.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

JS_REL = "assets/js/lesson-viewer.js"
CSS_REL = "assets/css/parmaga.css"
TEMPLATE_REL = "tools/templates/lesson-page.html.tmpl"
HTML_REL = (
    "courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html"
)
ASSETS_REL = (
    "assets/lessons/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01"
)

MANIFEST_REL = (
    "docs/content/manifests/programming-ai-baccalaureate-2/term-1/chapter-01/"
    "lesson-01.json"
)

with open(os.path.join(ROOT, MANIFEST_REL), "r", encoding="utf-8") as _manifest:
    PAGE_COUNT = json.load(_manifest)["declaredPageCount"]
PRINT_BLOCK_SHA1 = "a5ac1bfa37c4fe371d01e041b26d48b43d9f5d2b"
PRINT_BLOCK_LINES = 103


def read_text(relpath):
    with open(os.path.join(ROOT, relpath), "r", encoding="utf-8") as handle:
        return handle.read()


BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


def strip_comments(source):
    """يجرّد تعليقات JS فيقع الفحص على الكود التنفيذي وحده."""
    return BLOCK_COMMENT_RE.sub(" ", source)


class SourceTestCase(unittest.TestCase):
    """قراءة المصادر مرة واحدة لكل الصف."""

    @classmethod
    def setUpClass(cls):
        cls.js = read_text(JS_REL)
        cls.css = read_text(CSS_REL)
        cls.html = read_text(HTML_REL)
        cls.template = read_text(TEMPLATE_REL)

    def assert_absent(self, haystack, needles, label):
        for needle in needles:
            self.assertNotIn(
                needle, haystack, "{0}: العنصر المحرَّم {1!r} موجود".format(label, needle)
            )


class TestFullViewDefault(SourceTestCase):
    """المعايير 1 و2 و3 و4 و5 و8 — الوضع الافتراضي هو العرض الكامل."""

    def test_initial_phase_is_full(self):
        self.assertIn("phase: 'FULL'", self.js)
        self.assertIn("mode: 'static'", self.js)

    def test_init_does_not_load_a_page(self):
        """§2: لا fetch تلقائي. لا استدعاء loadPage في مسار التهيئة."""
        self.assertIn("setPhase('FULL');", self.js)
        self.assertNotIn("loadPage(start", self.js)

    def test_every_fetch_is_a_static_file(self):
        """كل جلب ملف ثابت: صفحة SVG، وخط زمن، وفهرس المقاطع.
        الثلاثة ملفات ثابتة على نفس الأصل، ولا شيء منها يبني مسارًا من مدخل."""
        self.assertEqual(3, self.js.count("window.fetch("))
        self.assertIn("audioUrl('timeline-' + lang + '.json')", self.js)
        self.assertIn("audioUrl('manifest.json')", self.js)
        self.assertIn("function audioUrl(name) { return AUDIO_BASE + name + AUDIO_VERSION; }", self.js)
        self.assertEqual(1, self.js.count("function loadPage("))
        self.assertIn("fetchSvg(page.src, signal)", self.js)

    def test_load_page_has_no_autoplay_parameter(self):
        self.assertIn("function loadPage(n) {", self.js)
        self.assertNotIn("function loadPage(n, autoplay)", self.js)
        for call in ("loadPage(n, ", "loadPage(start, ", "loadPage(state.current, "):
            self.assertNotIn(call, self.js, "نداء يحمل معامل ثانيًا: " + call)

    def test_static_pages_match_manifest_count_in_order(self):
        ids = re.findall(r'<li class="lesson-page" id="page-(\d+)"', self.html)
        self.assertEqual([str(i) for i in range(1, PAGE_COUNT + 1)], ids)

    def test_no_inline_svg_in_published_page(self):
        self.assertNotIn("<svg", self.html)

    def test_no_pen_node_in_published_page(self):
        self.assertNotIn('class="lesson-pen', self.html)

    def test_stage_is_created_hidden(self):
        self.assertIn("stage.hidden = true;", self.js)


class TestExplicitEntry(SourceTestCase):
    """المعايير 9 و10 و13 و14 — الدخول والتشغيل بفعل صريح."""

    def test_entry_guarded_by_full_phase(self):
        self.assertIn("function enterInteractive(quiet) {", self.js)
        self.assertIn("if (state.phase !== 'FULL') { return; }", self.js)

    def test_entry_is_bound_to_user_gestures_only(self):
        # أربعة مواضع، كلها إيماءات مستخدم صريحة: زر الوضع، وزر التشغيل في
        # وضع القراءة، واختيار صفحة من الشبكة، ومسار واحد لأزرار لوحة «⋯»
        # (runOrEnter) التي تدخل العرض ثم تؤدي فعلها. لا مسار آلي بينها،
        # فالعقد هو الإيماءة لا العدد واحد.
        self.assertIn("function enterInteractive(quiet) {", self.js)
        self.assertEqual(3, self.js.count("enterInteractive();"))
        self.assertEqual(1, self.js.count("enterInteractive(quiet);"))
        self.assertIn("function runOrEnter(action, quiet) {", self.js)
        self.assertIn("data-viewer-mode", self.html)

    def test_loading_then_idle(self):
        self.assertIn("setPhase('INTERACTIVE_LOADING');", self.js)
        self.assertIn("setPhase('INTERACTIVE_IDLE');", self.js)

    def test_success_path_does_not_start_motion(self):
        """runPlan لا يُستدعى من مسار نجاح التحميل، بل من startAnimation وحدها."""
        self.assertEqual(2, self.js.count("runPlan("))  # التعريف + startAnimation
        self.assertIn("function startAnimation() {", self.js)
        self.assertIn("setPhase('INTERACTIVE_RUNNING');", self.js)

    def test_five_phases_exist(self):
        for phase in (
            "FULL",
            "INTERACTIVE_LOADING",
            "INTERACTIVE_IDLE",
            "INTERACTIVE_RUNNING",
            "INTERACTIVE_PAUSED",
        ):
            self.assertIn("'" + phase + "'", self.js)

    def test_mode_is_derived_in_one_place(self):
        """ADR-0010 §7: mode مشتق لا مصدر ثانٍ — يُكتب في setPhase وحدها.

        النمط يستثني == و=== و!== بـlookahead، فلا تُحسب المقارنات إسنادًا.
        """
        writes = re.findall(r"state\.mode\s*=(?!=)", self.js)
        self.assertEqual(1, len(writes))
        setter = self.js.split("function setPhase(next) {")[1].split("\n  }")[0]
        self.assertIn("state.mode =", setter)


class TestSinglePanelAndIdleTimeout(SourceTestCase):
    """المعايير 16 و17 و18 و19 و22 و23 — اللوحة الواحدة والمهلة."""

    def test_single_open_panel_source(self):
        self.assertIn("function setOpenPanel(key) {", self.js)
        self.assertIn("var open = (state.openPanel === keys[i]);", self.js)

    def test_open_panel_is_written_through_one_path(self):
        """كل كتابة أخرى على openPanel هي تصفير في مسار التنظيف لا فتح."""
        writes = re.findall(r"state\.openPanel = (\S+?);", self.js)
        for value in writes:
            self.assertIn(value, ("key", "null"))

    def test_idle_timeout_is_exactly_5000(self):
        """ADR-0013 §6: المهلة الوحيدة صارت 5000ms. يُثبَّت التعريف الواحد
        وتُنفى القيمة القديمة، بلا عدّ رقم حرفي هشّ يكسره أي ثابت جديد."""
        self.assertIn("var PANEL_IDLE_MS = 5000;", self.js)
        self.assertEqual(1, self.js.count("var PANEL_IDLE_MS"))
        self.assertNotIn("8000", self.js)
        self.assertIn("}, PANEL_IDLE_MS);", self.js)

    def test_single_panel_timer_reference(self):
        self.assertIn("var panelTimer = null;", self.js)
        self.assertEqual(1, self.js.count("var panelTimer"))
        self.assertIn("function clearPanelTimer() {", self.js)
        self.assertIn("function armPanelTimer() {", self.js)
        self.assertIn("clearPanelTimer();\n    if (!state.openPanel)", self.js)

    def test_reset_sources_are_the_declared_four(self):
        for evt in ("click", "keydown", "change", "focusin"):
            self.assertIn(
                "controls.addEventListener('{0}', armPanelTimer);".format(evt), self.js
            )

    def test_no_forbidden_reset_sources(self):
        """التعليقات تُجرَّد أولًا: نصٌّ يَنفي mousemove ليس استعمالًا له،
        وإسقاط الاختبار بسبب توثيق المنع خطأ في الاختبار لا في الكود."""
        self.assert_absent(
            strip_comments(self.js), ["mousemove", "'scroll'", '"scroll"'], "المهلة"
        )

    def test_outside_click_collapses_the_open_panel(self):
        """ADR-0013 §3: مستمع واحد على المستند يطوي ولا يفتح، ويهمل النقر
        داخل الأدوات، ولا يمسّ مصادر إعادة ضبط المهلة الأربعة."""
        self.assertIn("function onDocumentClick(evt) {", self.js)
        # النموذج يفصل الضغط عن النقر: نقطة الضغط تحدد هل بدأت داخل اللوحة،
        # والحوارات الأخرى المفتوحة لا تطوي هذه اللوحة.
        self.assertIn("function onDocumentClick(evt) {", self.js)
        self.assertIn("var startedInside = pressInsideSheet;", self.js)
        self.assertIn("if (target && target !== open && el.controls && el.controls.contains(target)) { return; }", self.js)
        self.assertEqual(
            1, self.js.count("document.addEventListener('click', onDocumentClick);")
        )
        self.assertNotIn("document.addEventListener('click', armPanelTimer);", self.js)

    def test_aria_and_hidden_share_one_source(self):
        self.assertIn("if (panel) { panel.hidden = !open; }", self.js)
        self.assertIn(
            "btn.setAttribute('aria-expanded', open ? 'true' : 'false');", self.js
        )

    def test_sheets_trap_focus_and_escape(self):
        # تغيير عقد مقصود (B3): اللوحات صارت <dialog> بـshowModal، فالنموذج
        # يحبس التركيز فيها ويعالج Escape. الحبس هنا هو السلوك المطلوب لا عيب.
        self.assertIn("evt.preventDefault();", self.js)
        self.assertIn("function closeAllPanels() {", self.js)
        self.assertIn("Escape", self.js)
        # اللوحات تُفتح modal لا عاديًا: showModal يفعّل الحبس ويترك ما خلف
        # اللوحة غير قابل للتركيز. show() يفتحها بلا حبس — وهو ما يفعله
        # النموذج المرجعي، وتباعد مقصود هنا (نص PR).
        self.assertIn("showModal()", self.js)
        self.assertNotIn("dialog.show()", self.js)
        self.assertNotIn(".show();", self.js)

    def test_escape_closes_and_restores_focus(self):
        self.assertIn("function onControlsKeydown(evt) {", self.js)
        self.assertIn("setOpenPanel(null);\n    var btn = buttonFor(key);", self.js)


class TestUnifiedFloatingModel(SourceTestCase):
    """المعياران 6 و33 — نموذج واحد بلا اكتشاف جهاز ولا عتبة عرض."""

    def test_no_viewport_gated_interaction_model_in_js(self):
        self.assert_absent(
            self.js,
            ["state.floating", "applyFloating", "max-width: 799px"],
            "العوم الموحد",
        )

    def test_no_device_or_ua_detection(self):
        self.assert_absent(
            self.js + self.css,
            [
                "userAgent",
                "navigator.",
                "ontouchstart",
                "maxTouchPoints",
                "hover: none",
                "pointer: coarse",
            ],
            "اكتشاف الجهاز",
        )

    def test_the_stage_runway_is_the_bar_and_no_more(self):
        """مساحة التمرير أسفل الصفحة = ارتفاع الشريط + 24px، لا 55vh.

        55vh تركت ورقًا ميتًا يقارب ٣٦٠px على صفحة قصيرة عند 390x844. القيمة
        تُقاس من الشريط بعد التركيب وتُعاد عند تغيّر المقاس.
        """
        self.assertIn("function setStageRunway() {", self.js)
        self.assertIn("el.stage.style.marginBlockEnd = (h + 24) + 'px';", self.js)
        self.assertIn("setStageRunway();", self.js)
        self.assertNotIn("margin-block-end: 55vh", self.css)

    def test_reduced_motion_blocks_autoplay_and_the_pen(self):
        """ADR-0008: تحت تقليل الحركة لا بدء تلقائي ولا رسم تدريجي ولا قلم.

        كان دخول وضع العرض يشغّل الشرح من نفسه ويبني القلم، فتُكتب الصفحة
        تدريجيًا وسطر الحالة يقول إن الحركة بطلب. الحاجزان: الطلب لا يُرفع
        عند الدخول، والقلم لا يُبنى. والتشغيل يبقى فعل الطالب من زر التشغيل.
        """
        self.assertIn("startRequested = quiet ? false : !state.reduced;", self.js)
        self.assertIn("if (!root || !state.penVisible || state.reduced) { return null; }",
                      self.js)

    def test_reduced_motion_query_is_retained(self):
        self.assertIn("prefers-reduced-motion: reduce", self.js)

    def test_writing_button_starts_hidden_in_full(self):
        self.assertIn('data-viewer-disclosure="motion"', self.html)
        # تغيير عقد مقصود (DELTA 12): زر «⋯» كان يحمل hidden قديمًا مع display
        # يجعله مرئيًا. النموذج لا يحمله، والحالة تُدار بالدالة وحدها.
        motion_button = self.html.split('data-viewer-disclosure="motion"')[1].split(
            "</button>"
        )[0]
        self.assertNotIn("hidden", motion_button)
        # تغيير عقد مقصود: النموذج يجعل «المزيد» متاحًا دائمًا — السرعة
        # والصور والتخطي والبورد ليست حكرًا على وضع التشغيل.
        self.assertIn("function applyButtonVisibility() {", self.js)
        self.assertIn("if (el.fabMotion) { el.fabMotion.hidden = false; }", self.js)

    def test_writing_panel_starts_closed(self):
        # تغيير عقد مقصود (G3): اللوحتان صارتا <dialog>، والمغلق ما لا يحمل
        # open. الحارس نفسه: لا لوحة مفتوحة عند التحميل.
        for panel in ('nav', 'motion'):
            self.assertIn('data-viewer-panel="%s"' % panel, self.html)
            start = self.html.index('data-viewer-panel="%s"' % panel)
            tag_start = self.html.rindex('<dialog', 0, start)
            tag_end = self.html.index('>', start)
            self.assertNotIn("open", self.html[tag_start:tag_end])

    def test_pages_button_is_never_hidden_by_phase(self):
        nav_button = self.html.split('data-viewer-disclosure="nav"')[1].split(
            "</button>"
        )[0]
        self.assertNotIn(" hidden", nav_button)
        self.assertIn('class="viewer-bar-btn viewer-count"', self.html)
        self.assertIn("data-viewer-count", self.html)


class TestSpeedContract(SourceTestCase):
    """المعياران 27 و28 — ثماني سرعات مفردة بلا slider."""

    def test_closed_ordered_speed_list(self):
        self.assertIn(
            "var SPEEDS = [0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4];", self.js
        )

    def test_start_at_one(self):
        self.assertIn("var SPEED_START_INDEX = 3;", self.js)
        self.assertIn("speedIndex: SPEED_START_INDEX,", self.js)
        self.assertIn("speed: SPEEDS[SPEED_START_INDEX],", self.js)

    def test_old_continuous_range_is_gone(self):
        self.assert_absent(
            self.js, ["SPEED_MIN", "SPEED_MAX", "SPEED_STEP", "changeSpeed"], "السرعة"
        )

    def test_speed_is_chosen_from_five_declared_pills(self):
        """الحبّات الخمس المعلنة كما في النموذج، لا خطوة إبطاء/تسريع.

        تغيير عقد مقصود: لوحة «المزيد» تعرض 0.75× و1× و1.5× و2× و2.5× كما في
        النموذج، فاختيار السرعة صار بالضغط على حبّة معلنة بدل خطوة بين طرفي
        سلّم قديم. والسلّم نفسه (SPEEDS) باقٍ لمحرّك الحركة.
        """
        for rate in ("0.75", "1", "1.5", "2", "2.5"):
            self.assertIn('data-viewer-rate="%s"' % rate, self.html)
        self.assertIn(
            "el.rates = controls.querySelectorAll('[data-viewer-rate]');", self.js
        )
        self.assertIn("function onRateClick(evt) {", self.js)

    def test_exactly_one_pill_is_pressed(self):
        # النموذج يعرض المعدّل الفعّال: معدّل الشرح أثناء تشغيله، وإلا السرعة.
        self.assertIn(
            "el.rates[ri].setAttribute('aria-pressed', rv === shownRate ? 'true' : 'false');",
            self.js,
        )

    def test_the_bar_never_prints(self):
        """ADR-0011: الطباعة عقدها عدد الأوراق. الشريط ثابت، فلو طُبع تكرار
        على كل ورقة وزاد ورقة. بصمة كتلة الطباعة لا ترى هذا، فيُقاس هنا:
        لا قاعدة للشريط خارج @media screen."""
        css = strip_comments(self.css)
        out = []
        i = 0
        while True:
            j = css.find('@media screen', i)
            if j < 0:
                out.append(css[i:])
                break
            out.append(css[i:j])
            k = css.index('{', j)
            depth = 0
            while k < len(css):
                if css[k] == '{':
                    depth += 1
                elif css[k] == '}':
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            i = k + 1
        outside = '\n'.join(out)
        # القواعد القديمة خارج @media screen تضع display:flex عاديًا، وكتلة
        # الطباعة تلغيها. الخطر هو قاعدة !important أو تثبيت يغلب الطباعة.
        for rule in re.finditer(r'([^{}]+)\{([^{}]*)\}', outside):
            selector, body = rule.group(1), rule.group(2)
            if ('.lesson-viewer-controls' not in selector
                    and '.viewer-bar' not in selector):
                continue
            self.assertNotIn('!important', body,
                             'قاعدة شريط بـ!important خارج @media screen: ' + selector.strip())
            self.assertNotIn('position: fixed', body,
                             'شريط مثبّت خارج @media screen: ' + selector.strip())

    def test_no_narration_lesson_disables_the_transport(self):
        """الدرس بلا شرح مسجل: لا شريط نقل يعمل بلا شيء، ونص صريح يقولها."""
        self.assertIn("var AUDIO_AVAILABLE = false;", self.js)
        self.assertIn("el.play.setAttribute('aria-disabled', 'true');", self.js)
        self.assertIn("el.range.disabled = true;", self.js)
        self.assertIn("noNarration: { ar: 'لا يوجد شرح مسجل لهذا الدرس'", self.js)
        # الإعلان من داخل statusLine لا من استدعاء واحد عند التهيئة: كل سطر
        # حالة لاحق يمر من هناك، فلا يُمحى النص عند أول تحديث.
        self.assertIn("if (!AUDIO_AVAILABLE && !extra) { extra = t('noNarration'); }", self.js)

    def test_show_mode_is_live_and_driven_by_one_attribute(self):
        """B8: وضع العرض صار منقولًا، فالزر ظاهر ويقود سمة واحدة على body.

        كان الزر مخفيًا حين لم يكن للوضع كود؛ صار الآن هو المُدخل إلى الوضع،
        وسمة `data-viewer-stage` هي المالك الوحيد لما يظهر ويختفي.
        """
        self.assertNotIn("data-viewer-mode hidden", self.html)
        self.assertIn("data-viewer-mode", self.html)
        self.assertIn("data-viewer-stage", self.js)
        self.assertIn('.page-lesson[data-viewer-stage="on"] .lesson-head { display: none; }',
                      self.css)
        self.assertIn(".page-lesson .lesson-stage-zoom {", self.css)
        self.assertIn('.page-lesson .lesson-stage-zoom[data-zoomed="true"] > .lesson-stage {',
                      self.css)
        # اسم واحد لا اسمان: السمة القديمة `data-lesson-stage` لا تبقى في الشجرة.
        self.assertNotIn("data-lesson-stage", self.css + self.js + self.html)

    def test_the_sheets_respect_the_bar_they_sit_above(self):
        """سقف اللوحة وهامشها يحترمان الشريط، لا 80vh وحدها.

        في النموذج المرجعي كان درسان فقط، فما بلغت اللوحة الشريط. مع 14
        درسًا بلغته ورسمت فوقه 94px على 390. السقف الآن النافذة ناقص ارتفاع
        الشريط المقيس وهامشه، والهامش نفسه ارتفاع الشريط + 12.
        """
        css = self.css
        marker = "max-block-size: min(calc(100dvh - var(--viewer-bar-h, 106px) - 24px), 560px);"
        self.assertIn(marker, css)
        self.assertIn("margin: auto auto calc(var(--viewer-bar-h, 106px) + env(safe-area-inset-bottom, 0px) + 12px);", css)
        self.assertIn("overflow-y: auto;", css)
        # ولا سقف 58vh على قائمة الدروس: اللوحة وحدها هي الحاوية التي تُمرَّر.
        self.assertNotIn("max-block-size: 58vh;", css)
        listblock = css[css.index(".lesson-picker-list {"):]
        listblock = listblock[:listblock.index("}")]
        self.assertIn("max-block-size: none;", listblock)
        self.assertIn("overflow-y: visible;", listblock)

    def test_the_bar_height_is_measured_not_assumed(self):
        """--viewer-bar-h يُضبط من الارتفاع المقيس لا من 132px افتراضي.

        الفرق 26px كان يزيد المستند 134px ويترك فجوة 284px بعد آخر صفحة
        حيث تكفي 168. المتغيّر يقرأه حشو الصفحة وسقف اللوحة وهامشها.
        """
        self.assertIn("function setBarHeight() {", self.js)
        self.assertIn("document.documentElement.style.setProperty('--viewer-bar-h', h + 'px');", self.js)
        self.assertIn("new window.ResizeObserver(setBarHeight).observe(el.controls);", self.js)
        self.assertIn("var(--viewer-bar-h, 106px)", self.css)
        self.assertNotIn("var(--viewer-bar-h, 132px)", self.css)

    def test_the_top_strip_is_the_same_glass_as_the_bottom_bar(self):
        """الشريط العلوي زجاج كالشريط السفلي، بالقيم نفسها لا بقيم جديدة.

        النموذج المرجعي يترك الشريط ورقة مسطّحة والزجاج للشريط السفلي وحده؛
        قرار المالك أن السطحين عائلة واحدة. القيم منقولة من كتلة الشريط
        السفلي نفسها: blur 22px، saturate 1.4، حلقة الخشب، الظل.
        """
        css = self.css
        marker = "rgba(253, 251, 242, .66) !important;"
        at = css.index(marker, css.index(".page-lesson .lesson-switch"))
        block = css[at:css.index("}", at)]
        self.assertIn("blur(22px) saturate(1.4)", block)
        self.assertIn("rgba(122, 78, 40, .45)", block)
        self.assertIn("0 6px 24px rgba(122, 78, 40, .14)", block)
        # والاحتياطي حين لا backdrop-filter: سطح معتم لا شفاف.
        self.assertIn(".page-lesson .lesson-switch { background: rgba(253, 251, 242, .95) !important; }", css)
        # والقيم هي قيم الشريط السفلي حرفيًا.
        bar = css.split(".page-lesson .lesson-viewer-controls{")[1].split("}")[0]
        self.assertIn("blur(22px) saturate(1.4)", bar)
        self.assertIn("rgba(122, 78, 40, .45)", bar)

    def test_the_lesson_header_carries_no_eyebrow(self):
        """قرار المالك: سطر الترويسة ليس جزءًا من الصفحة، فلا يُنقل PORT-LIST 6.

        عاد مع نقل الشريط لأن البند 6 طلبه؛ أُزيل الآن من القالب والورقة
        والمنشئ، وبقي اسم المادة والصف في العنوان والوصف كما وضعهما البند 1.
        """
        self.assertNotIn("lesson-eyebrow", self.template)
        self.assertNotIn("lesson-eyebrow", self.html)
        self.assertNotIn("lesson-eyebrow", self.css)
        self.assertNotIn("{{LESSON_EYEBROW}}", self.template)
        # والصف يبقى في العنوان والوصف.
        self.assertIn("| برمجة تانية بكالوريا", self.html)

    def test_every_sheet_tile_enters_the_view_and_acts(self):
        """لوحة «⋯» في وضع القراءة: لا زر يجيب نقرة بصمت.

        في النموذج المرجعي كانت أربعة أزرار إمّا معطّلة بـdisabled فلا تطلق
        نقرًا، وإمّا حيّة ولا تفعل شيئًا حتى يبدأ الشرح. الآن كل زر يحتاج
        العرض التفاعلي يدخله ثم يفعل فعله، كما يفعل زر التشغيل.
        """
        self.assertIn("function runOrEnter(action, quiet) {", self.js)
        for fn in ("onSkip", "onReplay", "onReplayLine"):
            head = self.js.split("function %s() {" % fn)[1].split("\n")[1]
            self.assertIn("runOrEnter(%s);" % fn, head, fn)
        # القلم يدخل الوضع هادئًا: زر لا يقول إنه يشغّل لا يبدأ الشرح.
        pen = self.js.split("function onPenToggle() {")[1].split("\n")[1]
        self.assertIn("runOrEnter(onPenToggle, true);", pen)
        # الطلب المعلّق يُنفَّذ بعد التركيب في الفرعين، ويُفرَّغ عند الفشل.
        self.assertEqual(2, self.js.count("runPending();"))  # فرع البدء وفرع الجاهزية
        self.assertGreaterEqual(self.js.count("pendingAction = null;"), 3)
        fail = self.js.split("returnToFull('تعذّر تحميل العرض التفاعلي")[0][-240:]
        self.assertIn("pendingAction = null;", fail)
        plan = self.js.split("plan = buildPlan(root);")[1][:320]
        self.assertIn("pendingAction = null;", plan)
        # ولا تُعطَّل لأن الطالب في وضع القراءة.
        self.assertIn("if (el.replay) { el.replay.disabled = loading; }", self.js)
        self.assertIn("if (el.skip) { el.skip.disabled = loading; }", self.js)
        self.assertIn("el.penToggle.disabled = loading;", self.js)
        # والمعطّل يبدو معطّلًا: 0.45 بلا hover ولا تركيز.
        block = self.css.split(".page-lesson .viewer-btn[disabled] {")[1].split("}")[0]
        self.assertIn("opacity: 0.45;", block)
        self.assertIn("pointer-events: none;", block)

    def test_the_scroll_top_button_leaves_show_mode(self):
        """زر الصعود يخصّ الدرس الطويل، ولا وجود له في وضع العرض.

        قرار المالك: في وضع العرض صفحة واحدة على الشاشة، فلا شيء يُصعد
        إليه. النموذج المرجعي يبقيه دائمًا، وهذا تباعد مقصود. الإخفاء
        بالشفافية والانتقال لا بـdisplay، فلا يقفز عند الدخول والخروج.
        """
        self.assertIn('.page-lesson[data-viewer-stage="on"] .pg-top.is-visible {', self.css)
        block = self.css.split('.page-lesson[data-viewer-stage="on"] .pg-top.is-visible {')[1].split('}')[0]
        self.assertIn("visibility: hidden;", block)
        self.assertIn("pointer-events: none;", block)
        self.assertIn("transition: none;", block)
        self.assertNotIn("display: none", block)
        # ويبقى ظاهرًا في القراءة: القاعدة العامة لم تُمسّ.
        visible = self.css.split('.page-lesson .pg-top.is-visible {')[1].split('}')[0]
        self.assertIn("visibility: visible;", visible)
        self.assertIn("pointer-events: auto;", visible)

    def test_the_bar_page_pill_shows_the_number_alone(self):
        """حبّة الشريط السفلي تعرض الرقم وحده: قرار المالك لاختصار المساحة.

        ولا ينسحب على شيت الصفحات: حبّته تعرض الرقم والإجمالي كما في
        النموذج المرجعي، والعنصران منفصلان لا عنصر واحد.
        """
        self.assertIn("el.count.textContent = String(state.current);", self.js)
        self.assertIn('data-viewer-jump-value>1 من 49</span>', self.html)
        # الحبّة تعرض الرقم والإجمالي عبر جدول الترجمة، لا بسلسلة عربية
        # مبنية في الشيفرة، فلا يبقى اسم مختلط اللغة في الوضع الإنجليزي.
        self.assertIn(
            "el.jumpValue.textContent = t('pageOf', state.current, total);", self.js
        )

    def test_the_sheet_picker_shows_the_page_and_the_total(self):
        """شيت الصفحات يطابق النموذج: الرقم، ثم «من»، ثم عدد الصفحات."""
        self.assertIn("var total = (state.pages && state.pages.length) ? state.pages.length : 0;", self.js)
        self.assertIn('1 من {{DECLARED_PAGE_COUNT}}', self.template)
        # عنصران منفصلان: حبّة الشريط وحبّة الشيت لا تتشاركان نصًّا واحدًا.
        self.assertIn('data-viewer-count', self.html)
        self.assertIn('data-viewer-jump-value', self.html)

    def test_the_return_to_reading_sits_at_the_bottom_of_the_single_page(self):
        """باب ظاهر أسفل الصفحة المفردة، لا شيت يُفتح ويُغلق للرجوع.

        نفس فعل زر الوضع في الشيت، ويظهر في العرض التفاعلي وحده: مخفيّ في
        وضع القراءة فلا يزاحم الصفحات الكاملة، وبعد نص الصفحة في التدفّق
        فلا يغطّي اللوحة ولا الشريط.
        """
        self.assertIn('data-viewer-return-reading', self.template)
        self.assertIn('data-viewer-return-reading', self.html)
        self.assertIn('class="lesson-return" data-viewer-return>', self.template)
        self.assertIn(
            "el.returnReading.addEventListener('click', onReturnReading);", self.js
        )
        self.assertIn(".page-lesson .lesson-return { display: none; }", self.css)
        self.assertIn('[data-viewer-stage="on"] .lesson-return', self.css)
        self.assertIn("min-block-size: var(--pg-touch-target);", self.css)

    def test_a_seek_carries_its_time_into_the_narration_load(self):
        """القفزة داخل المقطع تصل إلى الصوت بعد تحميل بياناته، لا قبله.

        كتابة currentTime قبل loadedmetadata تُسقطها إعادة تحميل المصدر،
        فكان السحب يعيد الصفحة والمقطع إلى الصفر. والمؤشر يُقرأ بعد حساب
        نوافذ السطور، وإلا قرأ نوافذ الخطة السابقة فعاد إلى أول سطر.
        """
        self.assertIn("function startNarration(gen, at)", self.js)
        self.assertIn("startNarration(gen, fromTime);", self.js)
        self.assertIn("function applyPendingSeek(a)", self.js)
        self.assertIn("applyPendingSeek(a); paintProgress();", self.js)
        self.assertIn("if (fromTime > 0) { fromIdx = queueIndexAt(fromTime); }", self.js)
        self.assertNotIn("try { narration.el.currentTime = fromTime; }", self.js)
        # الشريط ملك الإصبع أثناء السحب: لا يُكتب فوقه التقدّم، ولا يُقرأ
        # حدث change قيمة صفر فيقفز إلى أول الصفحة.
        self.assertIn("    rangeBusy = true;\n    seekToFraction(f);", self.js)
        self.assertIn("paintProgress();", self.js.split("function seekToFraction")[1].split("function queueIndexAt")[0])

    def test_the_sheet_has_one_mode_entry_and_nothing_else(self):
        """زر وضع واحد لكل حالة، ولا زر ثانٍ بجانبه.

        «الرجوع للقراءة» و«وضع القراءة» كانا الباب نفسه بلفظين، ثم صار
        «الدرس كامل» الباب الثالث. قرار المالك: زر واحد بلا «الدرس كامل»،
        والرجوع إلى القراءة يقوم به زر الوضع وحده، ومعه الباب الظاهر أسفل
        الصفحة المفردة.
        """
        self.assertNotIn("data-viewer-full-lesson", self.html)
        self.assertNotIn("data-viewer-full-lesson", self.template)
        self.assertNotIn("onFullLesson", self.js)
        self.assertNotIn("el.fullLesson", self.js)
        self.assertNotIn("data-viewer-reading", self.html)
        self.assertNotIn("data-viewer-reading", self.js)
        self.assertNotIn("onReadingMode", self.js)
        # الزر الواحد يبدّل لفظه بين الحالتين.
        self.assertIn("'الرجوع للقراءة'", self.js)
        self.assertIn("'تشغيل العرض التفاعلي لهذه الصفحة'", self.js)
        # سطر الحالة يحمل اسم الوضع، وهو غير الزر.
        self.assertIn("fullLesson: { ar: 'الدرس الكامل', en: 'Full lesson' }", self.js)

    def test_progress_row_is_a_real_range_control(self):
        # تغيير عقد مقصود (B6): النموذج يجعل صفّ التقدّم مدىً حقيقيًا يُسحب
        # ويُنقر، ويقود خط الزمن. كان الاختبار يمنع السحب؛ صار يطلبه.
        self.assertIn('type="range"', self.html)
        self.assertIn("data-viewer-range", self.html)
        self.assertIn("function onRangeInput(", self.js)
        self.assertIn("function seekToFraction(", self.js)
        self.assertIn("timeline-", self.js)


class TestLanguageSwitch(SourceTestCase):
    """تبديل اللغة أثناء الجريان: خطة بنوافذ، ونبض واجهة يعمل.

    onLangClick كان يطلب خط الزمن ثم يعيد البناء في اللحظة نفسها. الجلب غير
    متزامن، فكان applyLineWindows يقرأ خط زمن اللغة الجديد فارغًا، فيعود
    بلا نوافذ: القلم يسير بلا وقت، والزمن والشريط والمعلَن يتجمدون عند أول
    قيمة لأن نبض syncTick لا يعمل بلا نوافذ.
    """

    def test_the_rebuild_waits_for_the_new_timeline(self):
        self.assertIn("function loadTimeline(lang)", self.js)
        self.assertIn("tlWait: { ar: null, en: null }", self.js)
        self.assertIn("return narration.tlWait[lang];", self.js)
        self.assertIn("var ready = loadTimeline(lang);", self.js)
        self.assertIn("ready.then(rebuild);", self.js)
        # إعادة البناء نفسها لا تُستدعى قبل وصول خط الزمن.
        branch = self.js.split("var ready = loadTimeline(lang);")[1].split("function saveRec")[0]
        self.assertNotIn("      startAnimation();" + chr(10) + "      return;", branch)

    def test_the_paint_pulse_does_not_depend_on_the_plan(self):
        self.assertIn("function armPaint()", self.js)
        self.assertIn("function stopPaint()", self.js)
        self.assertIn("stopPaint();" + chr(10) + "    sync.on = false;", self.js)
        armed = self.js.split("function armSync(a)")[1].split("function pauseNarration")[0]
        self.assertIn("armPaint();", armed)
        # النبض يقف عند نهاية المقطع وعند الخطأ، فلا يظل يعمل بلا مقطع.
        self.assertIn("stopPaint(); paintProgress(); updateButtons();", self.js)
        self.assertIn("stopPaint(); updateButtons(); paintProgress();", self.js)


class TestPenContract(SourceTestCase):
    """المعايير 24 و25 و26 مع ADR-0013 §2 — قلم واحد واقعي محلي بالكامل،
    وزر إظهار وإخفاء واحد، والاختيار في ذاكرة الجلسة وحدها."""

    def test_pen_is_one_local_multipart_shape(self):
        self.assertIn("var PEN_PARTS = [", self.js)
        for part in ("nib", "tip", "collar", "body", "grip", "gloss", "cap"):
            self.assertIn("cls: '" + part + "'", self.js)
            self.assertIn(".lesson-pen-" + part, self.css)

    def test_geometry_constants_are_declared(self):
        for name in ("PEN_NOMINAL_LEN", "PEN_TILT_DEG", "PEN_ANGLE_BASE",
                     "PEN_TILT_WOBBLE", "PEN_LEN_PER_LINE", "PEN_BASELINE_RATIO"):
            self.assertIn("var " + name + " =", self.js)

    def test_body_extends_below_the_written_line(self):
        """الجسم إلى أسفل السطر الجاري فلا يحجب ما كُتب فوقه في الاتجاهين."""
        self.assertIn("var PEN_ANGLE_BASE = 180 - PEN_TILT_DEG;", self.js)
        self.assertIn("var angle = dir * PEN_ANGLE_BASE", self.js)

    def test_direction_covers_rtl_and_ltr(self):
        self.assertIn("function writesRtl(node) {", self.js)
        self.assertIn("function hasRtlChars(text) {", self.js)
        self.assertIn("var dir = rtl ? -1 : 1;", self.js)

    def test_no_external_pen_asset(self):
        """§11: الهندسة محلية بالكامل، بلا dependency ولا CDN ولا خط أيقونات."""
        css = self.css
        for weight in (400, 700):
            cairo_face = (
                "\n@font-face {\n"
                '  font-family: "Cairo";\n'
                "  font-style: normal;\n"
                f"  font-weight: {weight};\n"
                "  font-display: swap;\n"
                f'  src: url("../fonts/Cairo-{weight}.woff2") format("woff2");\n'
                "}\n"
            )
            self.assertEqual(css.count(cairo_face), 1, f"Cairo {weight} @font-face")
            css = css.replace(cairo_face, "\n", 1)
        # الأيقونات أقنعة SVG مضمّنة في CSS نفسه: بايتات محلية في الملف، لا
        # طلب شبكة ولا خط أيقونات. تُزال أولًا ثم يُفحص الباقي، لأن مسار
        # xmlns في الـdata URI يحمل "http://www.w3.org" وهو ليس جلبًا خارجيًا.
        inline_masks = re.findall(r'url\("data:image/svg\+xml,[^"]*"\)', css)
        # 5 بلاطات + 6 أيقونات بورد (الممحاة، التحريك، تراجع، إعادة، السلة،
        # سهم الإخفاء) + قلمان: `--pg-pen` للجسم و`--pg-pen-halo` للحدّ الورقي
        # حوله. لونا الحبر دائرة بلون لا قناع، فلا يُحسبان هنا. العدد مثبّت لا
        # مفتوح، ونزل من 15 إلى 13 لأن سهم التبويب خرج مع القلم: كان سطرَي قناع
        # (‎-webkit وstandard) فصار مكانه إعلانان للقلم وهالته.
        self.assertEqual(
            len(inline_masks), 13, "خمس بلاطات وست أيقونات بورد وقلم بهالة"
        )
        css = re.sub(r'url\("data:image/svg\+xml,[^"]*"\)', " ", css)
        self.assert_absent(
            css,
            ["cdn", "https://", "http://", "url(", "@import", "font-face"],
            "أصول القلم في CSS",
        )
        for spec in ("tag: 'polygon'", "tag: 'rect'"):
            self.assertIn(spec, self.js, "جزء قلم غير محلي: " + spec)

    def test_pen_created_only_on_explicit_play(self):
        """ensurePen: التعريف، وstartAnimation، والإظهار أثناء الجريان."""
        self.assertEqual(3, self.js.count("ensurePen("))
        self.assertIn("if (state.penVisible) { ensurePen(activeRoot); }", self.js)
        self.assertIn("state.phase === 'INTERACTIVE_RUNNING' && activeRoot", self.js)

    def test_one_toggle_replaces_the_three_shape_buttons(self):
        self.assert_absent(
            self.js,
            ["PEN_SHAPES", "PEN_ORDER", "setPenShape", "penShape", "togglePen"],
            "القلم القديم",
        )
        self.assert_absent(
            self.html, ["data-viewer-pen-shape", "viewer-pen-group"], "القلم القديم"
        )
        self.assertEqual(1, self.html.count("data-viewer-pen"))

    def test_toggle_names_the_next_action(self):
        """كزر التشغيل: اسم الفعل التالي لا وصف الحالة، ولا aria-pressed
        مع اسم متغيّر فلا تُعلن الحالة مرتين."""
        self.assertIn(
            "state.penVisible ? 'إخفاء القلم' : 'إظهار القلم'", self.js
        )
        self.assertIn(">إخفاء القلم</button>", self.html)
        # ADR-0013 §2: الاسم يحمل الفعل التالي، ولا aria-pressed معه، فلا
        # يقول القارئ الصوتي «إخفاء القلم، مضغوط». عقد النموذج انعكس هنا
        # بقرار المالك لأن الـADR يعلو عليه.
        self.assertNotIn("data-viewer-pen aria-pressed", self.html)
        self.assertNotIn("el.penToggle.setAttribute('aria-pressed'", self.js)

    def test_visibility_choice_is_session_memory_only(self):
        self.assertIn("function setPenVisibility(on) {", self.js)
        self.assertIn("state.penVisible = next;", self.js)


class TestNoPersistence(SourceTestCase):
    """المعيار 29 — صفر تخزين دائم وصفر persistence في الـURL."""

    def test_no_storage_apis(self):
        self.assert_absent(
            self.js + self.css + self.html,
            [
                "localStorage",
                "sessionStorage",
                "indexedDB",
                "document.cookie",
                "caches.",
                "Cache(",
            ],
            "التخزين",
        )

    def test_url_carries_page_only(self):
        self.assertIn("var target = '#page-' + n;", self.js)
        self.assert_absent(
            self.js,
            ["?speed", "?mode", "?pen", "searchParams", "URLSearchParams"],
            "الـURL",
        )


class TestHistoryContract(SourceTestCase):
    """المعيار 31 — التاريخ يغيّر الصفحة فقط."""

    def test_both_history_events_bound(self):
        self.assertIn("window.addEventListener('popstate', onHistoryNav);", self.js)
        self.assertIn("window.addEventListener('hashchange', onHistoryNav);", self.js)

    def test_history_path_goes_through_goto_only(self):
        handler = self.js.split("function onHistoryNav() {")[1].split("\n  }")[0]
        self.assertIn("goTo(n, true);", handler)
        self.assert_absent(
            handler, ["loadPage", "enterInteractive", "startAnimation"], "التاريخ"
        )

    def test_invalid_fragment_is_ignored(self):
        self.assertIn("if (!m) { return; }", self.js)

    def test_full_phase_page_change_does_not_fetch(self):
        goto = self.js.split("function goTo(n, fromHistory) {")[1].split("\n  }")[0]
        self.assertIn("if (state.phase === 'FULL') {", goto)
        self.assertIn("return;", goto)


class TestTeardownContract(SourceTestCase):
    """المعيار 32 — الـ13 بندًا والعودة السليمة إلى FULL."""

    def test_return_to_full_exists_and_is_the_failure_path(self):
        self.assertIn("function returnToFull(message) {", self.js)
        self.assertIn("returnToFull('تعذّر تحميل العرض التفاعلي", self.js)

    def test_all_cleanup_steps_present(self):
        body = self.js.split("function returnToFull(message) {")[1].split(
            "\n  function onToggleMode"
        )[0]
        for step in (
            "bumpGeneration();",
            "abortFetch();",
            "clearAllTimers();",
            "clearPanelTimer();",
            "state.resume = null;",
            "destroyPen();",
            "teardownStage();",
            "el.stage.hidden = true;",
            "state.mounted = false;",
            "setPhase('FULL');",
            "removeAttribute('data-viewer-active')",
            "closeAllPanels();",
        ):
            self.assertIn(step, body, "خطوة التنظيف الغائبة: " + step)

    def test_abort_controller_is_used(self):
        self.assertIn("new window.AbortController()", self.js)
        self.assertIn("state.controller.abort()", self.js)

    def test_generation_guard_on_callbacks(self):
        self.assertGreaterEqual(self.js.count("isStale(gen)"), 3)

    def test_teardown_is_idempotent_by_guards(self):
        """كل خطوة محروسة بفحص وجود، فلا تعتمد على عقدة أو مؤقت أو طلب."""
        self.assertIn("if (panelTimer !== null) {", self.js)
        self.assertIn("if (state.pen && state.pen.parentNode) {", self.js)
        self.assertIn("if (state.controller) {", self.js)
        self.assertIn("if (el.stage) {", self.js)


class TestPrintContractFrozen(SourceTestCase):
    """ADR-0011 مجمَّد — كتلة @media print لم تُمسّ."""

    def test_print_block_fingerprint_is_unchanged(self):
        """تُحسب البصمة على البايتات كما يفعل الحارس G4 بـsed | sha1sum.

        المستودع CRLF بنص §2 من دفتر الأدلة، فتطبيع النهايات قبل الهاش
        ينتج قيمة أخرى ويكسر التكافؤ بين الاختبار والحارس.
        """
        with open(os.path.join(ROOT, CSS_REL), "rb") as handle:
            data = handle.read()
        at = data.find(b"\r\n@media print {")
        self.assertNotEqual(-1, at, "كتلة @media print غير موجودة")
        block = data[at + 2:]
        self.assertEqual(PRINT_BLOCK_LINES, block.count(b"\n"))
        self.assertEqual(PRINT_BLOCK_SHA1, hashlib.sha1(block).hexdigest())

    def test_no_page_rule_outside_the_print_block(self):
        before = self.css.split("@media print {")[0]
        self.assertNotIn("@page", before)


class TestLessonAssetsUntouched(unittest.TestCase):
    """أصول SVG خارج النطاق — عددها وأسماؤها كما هي."""

    def test_canonical_assets_match_manifest_count(self):
        directory = os.path.join(ROOT, ASSETS_REL)
        names = sorted(
            name for name in os.listdir(directory) if name.endswith(".svg")
        )
        self.assertEqual(PAGE_COUNT, len(names))
        self.assertEqual(
            ["page-{0:03d}.svg".format(i) for i in range(1, PAGE_COUNT + 1)], names
        )


class TestStyleContract(SourceTestCase):
    """عقد CSS: أشكال القلم، والعوم الموحد، وحد الطباعة."""

    def test_pen_part_classes_exist(self):
        for part in ("nib", "tip", "collar", "body", "grip", "gloss", "cap"):
            self.assertIn(".lesson-pen-" + part, self.css)

    def test_no_viewport_switch_of_the_interaction_model(self):
        self.assertNotIn("max-width: 799px", self.css)

    def test_screen_guard_used_for_floating_layer(self):
        self.assertIn("@media screen", self.css)

    def test_safe_area_respected(self):
        self.assertIn("env(safe-area-inset-bottom", self.css)


class TestViewerControlAffordance(SourceTestCase):
    """ADR-0014 — affordance ساكن، وتحويم محروس، وضغط داخلي."""

    @staticmethod
    def _balanced_block(source, header):
        start = source.index(header)
        opening = source.index("{", start + len(header))
        depth = 0
        for index in range(opening, len(source)):
            if source[index] == "{":
                depth += 1
            elif source[index] == "}":
                depth -= 1
                if depth == 0:
                    return source[start:index + 1]
        raise AssertionError("كتلة CSS غير مكتملة: " + header)

    @staticmethod
    def _rule_body(source, selector):
        match = re.search(
            r"(?m)^[ \t]*" + re.escape(selector) + r"\s*\{([^{}]*)\}",
            source,
        )
        if match is None:
            raise AssertionError("قاعدة CSS غير موجودة: " + selector)
        return match.group(1)

    def test_fab_idle_shadow_uses_panel_token(self):
        body = self._rule_body(self.css, ".page-lesson .viewer-fab")
        self.assertIn("box-shadow: var(--pg-shadow-panel);", body)

    def test_fab_is_a_readable_text_pill(self):
        body = self._rule_body(self.css, ".page-lesson .viewer-fab")
        self.assertIn("width: auto;", body)
        self.assertIn("min-width: var(--pg-touch-target);", body)
        self.assertIn("min-height: var(--pg-touch-target);", body)
        self.assertIn(
            "padding: var(--pg-space-2) var(--pg-space-4);",
            body,
        )
        self.assertIn("border-radius: var(--pg-radius-control);", body)
        self.assertIn("font-size: var(--pg-font-size-value);", body)
        self.assertNotIn("border-radius: 50%;", body)

        text = self._rule_body(
            self.css,
            ".page-lesson .viewer-fab-text",
        )
        self.assertIn("font-size: inherit;", text)
        self.assertIn("white-space: nowrap;", text)

    def test_viewer_hovers_are_inside_fine_pointer_guard(self):
        header = "@media (hover: hover) and (pointer: fine)"
        guard = self._balanced_block(self.css, header)
        self.assertIn(".viewer-btn:hover", guard)
        self.assertIn(".page-lesson .viewer-fab:hover", guard)
        self.assertIn(".viewer-btn[disabled]:hover", guard)

        outside = self.css.replace(guard, "", 1).split("@media print {", 1)[0]
        self.assertNotRegex(
            outside,
            r"(?m)^\s*(?:\.viewer-btn(?:\[disabled\])?|"
            r"\.page-lesson \.viewer-fab):hover",
        )

    def test_active_states_use_inset_shadow(self):
        selector = ".viewer-btn:active,\n.page-lesson .viewer-fab:active"
        body = self._rule_body(self.css, selector)
        self.assertIn("box-shadow:", body)
        self.assertIn("inset", body)

    def test_focus_and_active_shadows_compose_for_fab(self):
        generic = self._rule_body(
            self.css,
            (
                "a:focus-visible,\n"
                "button:focus-visible,\n"
                "summary:focus-visible"
            ),
        )
        self.assertIn("outline:", generic)

        focus = self._rule_body(
            self.css,
            ".page-lesson .viewer-fab:focus-visible",
        )
        self.assertIn("outline:", focus)
        self.assertIn("var(--pg-focus-offset) var(--pg-paper)", focus)
        self.assertIn("var(--pg-shadow-panel)", focus)

        active_focus = self._rule_body(
            self.css,
            ".page-lesson .viewer-count:active:focus-visible",
        )
        self.assertIn("var(--pg-focus-offset) var(--pg-paper)", active_focus)
        self.assertIn("inset", active_focus)

        self.assertIn("viewer-btn", self.html)
        self.assertIn("viewer-count", self.html)

    def test_phase_interaction_rules_have_no_motion_effects(self):
        phase = self.css.split("/* ADR-0014:", 1)[1].split(
            "@media (prefers-reduced-motion: reduce)", 1
        )[0]
        self.assert_absent(
            phase,
            ["transform", "transition", "animation", "@keyframes"],
            "ADR-0014",
        )

    def test_phase_rules_precede_the_frozen_print_block(self):
        self.assertLess(
            self.css.index("/* ADR-0014:"),
            self.css.index("@media print {"),
        )


class TestOneGestureStart(SourceTestCase):
    """ADR-0013 §4 و§5 و§8 — الإيماءة الواحدة: طلب عابر مربوط بجيل تحميل
    واحد، يُستهلك مرة واحدة، ولا يتسرب إلى تنقّل ولا تاريخ ولا إعادة تحميل."""

    def test_transient_request_flags_declared_once(self):
        self.assertIn("var startRequested = false;", self.js)
        self.assertIn("var pendingStart = null;", self.js)
        self.assertEqual(1, self.js.count("var startRequested"))
        self.assertEqual(1, self.js.count("var pendingStart"))

    def test_request_is_raised_only_by_the_entry_gesture_and_the_advance(self):
        """رفع الراية موضعان لا أكثر: enterInteractive عند الدخول، وadvancePage
        عند نهاية المقطع. لا goTo ولا onJump ولا onHistoryNav ولا onReplay
        يطلب بدءًا، فلا autoplay من أي مسار آخر."""
        # استئناف التشغيل، ودخول العرض (مشروطةً بتقليل الحركة، ADR-0008).
        self.assertEqual(1, self.js.count("startRequested = true;"))
        self.assertEqual(1, self.js.count("startRequested = quiet ? false : !state.reduced;"))
        # والتشغيل المتصل: ADR-0013 تعديل 1 — الصفحة التالية تبدأ وحدها كما في
        # النموذج، والراية مشروطة هنا وحدها لأن النموذج يرفعها بلا شرط.
        advance = self.js.split("function advancePage() {")[1].split("\n  }")[0]
        self.assertIn("startRequested = !state.reduced;", advance)
        gesture = self.js.split("function enterInteractive(quiet) {")[1].split("\n  }")[0]
        self.assertIn("setOpenPanel(null);", gesture)
        self.assertIn("startRequested = quiet ? false : !state.reduced;", gesture)
        self.assertIn("loadPage(state.current);", gesture)
        self.assertNotIn("startAnimation", gesture)

    def test_request_is_consumed_at_the_top_of_load_page(self):
        """الاستهلاك في أول سطرين، فلا يتسرب الطلب إلى نداء تحميل لاحق."""
        self.assertIn(
            "function loadPage(n) {\n    var wanted = startRequested;\n"
            "    startRequested = false;",
            self.js,
        )

    def test_request_is_bound_to_one_generation(self):
        self.assertIn("pendingStart = wanted ? gen : null;", self.js)
        writes = re.findall(r"pendingStart = (.+?);", self.js)
        for value in writes:
            self.assertIn(value, ("null", "wanted ? gen : null"))

    def test_request_is_consumed_once_after_a_successful_fetch(self):
        self.assertIn(
            "var wantStart = (pendingStart === gen);\n      pendingStart = null;",
            self.js,
        )
        self.assertEqual(1, self.js.count("var wantStart"))

    def test_start_branch_opens_panel_then_runs_then_focuses(self):
        branch = self.js.split("if (wantStart) {")[1].split("\n      } else {")[0]
        # تغيير عقد مقصود (DELTA 21): النموذج لا يفتح لوحة عند الدخول؛ يبدأ
        # الحركة وينقل التركيز إلى زر التشغيل. فتح «المزيد» هنا كان عيبًا.
        self.assertNotIn("setOpenPanel('motion');", branch)
        self.assertIn("startAnimation();", branch)
        self.assertIn("el.play.focus();", branch)

    def test_no_request_path_stays_static(self):
        """نجاح التحميل وحده لا يبدأ حركة: يُعلن الجهوز وتُحدَّث الأزرار."""
        # النص صار من جدول اللغة نفسه (عربي/إنجليزي)، والفرع لا يبدأ حركة.
        self.assertIn("ready: { ar: 'جاهزة — اضغط تشغيل العرض'", self.js)
        self.assertIn("setStatus(statusLine(t('ready')));", self.js)

    def test_cancel_everything_drops_the_bound_request(self):
        body = self.js.split("function cancelEverything() {")[1].split("\n  }")[0]
        self.assertIn("pendingStart = null;", body)

    def test_return_to_full_cancels_any_pending_request(self):
        body = self.js.split("function returnToFull(message) {")[1].split("\n  }")[0]
        self.assertIn("startRequested = false;", body)
        self.assertIn("pendingStart = null;", body)


class TestContinuousPlayback(SourceTestCase):
    """ADR-0013 تعديل 1 — نهاية المقطع في صفحة لها خليفة بمقطع تبدأ الصفحة
    التالية صوتها وحدها، والمسار منسوخ من النموذج المرجعي لا معاد بناؤه."""

    def setUp(self):
        self.advance = self.js.split("function advancePage() {")[1].split("\n  }")[0]

    def test_advance_raises_the_request_before_go_to(self):
        # النموذج: startRequested = true; ثم goTo(n). غياب السطر هو العيب
        # المُبلَّغ عنه في b58bc91: الصفحة تُقلب وتقف بلا صوت.
        self.assertIn("startRequested = !state.reduced;", self.advance)
        self.assertLess(
            self.advance.index("startRequested = !state.reduced;"),
            self.advance.index("goTo(n);"),
        )

    def test_advance_guards_precede_the_request(self):
        # لا راية بعد آخر صفحة ولا على صفحة بلا مقطع: الحارسان يسبقان الرفع.
        request = self.advance.index("startRequested = !state.reduced;")
        self.assertLess(
            self.advance.index("if (n > state.pages.length) { return; }"), request
        )
        self.assertLess(
            self.advance.index("if (!hasNarration(n, narration.lang)) { return; }"),
            request,
        )

    def test_advance_still_requires_the_interactive_mode(self):
        self.assertIn(
            "if (state.mode !== 'interactive' || !NARRATION_MODE) { return; }",
            self.advance,
        )

    def test_schedule_advance_waits_for_the_end_and_a_narrated_successor(self):
        body = self.js.split("function scheduleAdvance() {")[1].split("\n  }")[0]
        self.assertIn(
            "if (!autoAdvance || state.current >= state.pages.length) { return; }", body
        )
        self.assertIn("if (!hasNarration(state.current + 1, narration.lang)) { return; }", body)
        self.assertIn("}, 500);", body)

    def test_reduced_motion_keeps_the_single_page_stop(self):
        # تباعد مقصود عن النموذج: النموذج يرفع الراية بلا شرط، ونحن نحمي
        # ADR-0008. يُعلن في PR ولا يُخفى.
        self.assertIn("startRequested = !state.reduced;", self.advance)
        self.assertNotIn("startRequested = true;", self.advance)


class TestIdleCountSuspendedWhileRunning(SourceTestCase):
    """ADR-0013 §6 و§7 — عدّ الخمول معلّق أثناء INTERACTIVE_RUNNING،
    والاقتران بالحالة في مسار setPhase الواحد لا في كل مخرج على حِدة."""

    def test_arm_guards_before_scheduling(self):
        # النموذج يضيف حارسًا ثالثًا: شبكة الصفحات المفتوحة لا يطويها خمول.
        self.assertIn("if (!state.openPanel) { return; }", self.js)
        self.assertIn("if (jumpOpen()) { return; }", self.js)
        self.assertIn("if (state.phase === 'INTERACTIVE_RUNNING') { return; }", self.js)
        self.assertIn("panelTimer = window.setTimeout(function () {", self.js)

    def test_stale_callback_cannot_collapse_while_running(self):
        self.assertIn(
            "      panelTimer = null;\n"
            "      if (!state.openPanel) { return; }\n"
            "      if (state.phase === 'INTERACTIVE_RUNNING') { return; }",
            self.js,
        )

    def test_phase_transitions_own_the_timer(self):
        setter = self.js.split("function setPhase(next) {")[1].split("\n  }")[0]
        self.assertIn("var prev = state.phase;", setter)
        self.assertIn("if (next === 'FULL') { clearPanelTimer(); }", setter)
        self.assertIn(
            "else if (next === 'INTERACTIVE_RUNNING') { clearPanelTimer(); }", setter
        )
        self.assertIn(
            "else if (prev === 'INTERACTIVE_RUNNING') { armPanelTimer(); }", setter
        )


class TestEntryButtonPromise(SourceTestCase):
    """ADR-0013 §5 — الاسم يصدق في وعده، والعودة إلى الكامل لا تعيد الحركة."""

    def test_entry_label_promises_playback(self):
        # النموذج يسمّي الفعلين صراحةً: الدخول «تشغيل العرض التفاعلي لهذه
        # الصفحة»، والخروج «الرجوع للقراءة» بدل «عرض الدرس كاملًا» الذي لم
        # يكن يقول ما يفعله الزر.
        self.assertIn("'تشغيل العرض التفاعلي لهذه الصفحة'", self.js)
        self.assertIn("'الرجوع للقراءة'", self.js)

    def test_loading_disables_entry_and_motion_buttons(self):
        # النموذج يضيف انتظار الصوت إلى انتظار الصفحة، ويُبقي التعطيل معلنًا.
        self.assertIn(
            "var loading = (state.phase === 'INTERACTIVE_LOADING')"
            " || !!state.audioStarting;",
            self.js,
        )
        self.assertIn("el.mode.disabled = loading;", self.js)
        self.assertIn(
            "var canAnimate = interactive && state.mounted && !!activePlan"
            " && !loading;",
            self.js,
        )

    def test_return_to_full_does_not_restart_motion(self):
        body = self.js.split("function onToggleMode() {")[1].split("\n  }")[0]
        self.assertIn(
            "if (state.phase === 'FULL') { enterInteractive(); return; }", body
        )
        self.assertIn("returnToFull(null);", body)
        self.assertNotIn("startAnimation", body)


if __name__ == "__main__":
    unittest.main()
