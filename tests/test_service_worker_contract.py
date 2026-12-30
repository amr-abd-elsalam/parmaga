"""
PARMAGA — عقد عامل الخدمة — ADR-0033.

تحليل ثابت على بايتات المستودع: لا شبكة، ولا متصفح، ولا تبعية خارجية.
ما يثبته: أن sw.js مخبوز من الملفات لا من رقم مكتوب بيد (BUILD وقائمة
القشرة)، وأن كل مسار في القشرة موجود على القرص، وأن كل صفحة تُسجّل العامل،
وأن مفتاح الإيقاف دائم لا لمرة واحدة، وأن سقف التخزين معلن ومقيس.
"""

import hashlib
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import publish_lesson  # noqa: E402
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / 'sw.js'
REGISTER = ROOT / 'assets' / 'js' / 'sw-register.js'
OFFLINE = ROOT / 'offline.html'
INDEX = ROOT / 'index.html'
AUDIO_CAP = 60 * 1024 * 1024
AD_PNG = '/assets/images/amr-abdelsalam-ad.png'


def sw_text():
    return SW.read_bytes().decode('utf-8')


def expected_build():
    """من الدالة نفسها التي يبني بها الختم، لا نسخة ثانية قد تتخلّف."""
    return publish_lesson.service_worker_build()


def static_re():
    """بدائل STATIC_RE كما هي في الملف، لا كسلسلة تُبحث عنها."""
    line = next((row for row in sw_text().splitlines()
                 if row.startswith('var STATIC_RE = ')), '')
    body = line.split('=', 1)[1].strip().strip(';')
    body = body[1:body.rindex('/')]
    return body[body.index('(') + 1:body.rindex(')')].split('|')


def page_ad_renditions():
    """مقاسات WebP التي يمكن لـ<picture> في الرئيسة أن تختارها فعلًا."""
    html = INDEX.read_bytes().decode('utf-8')
    block = re.search(r'<picture class="advertisement-picture">.*?</picture>', html, re.S)
    return sorted(set(re.findall(r'/assets/images/amr-abdelsalam-ad-[0-9]+\.webp',
                                 block.group(0))))


def pages():
    found = sorted(ROOT.glob('**/index.html')) + sorted(ROOT.glob('**/404.html'))
    return [p for p in found if '.git' not in p.parts]


class ServiceWorkerContract(unittest.TestCase):

    def test_sw_is_lf(self):
        self.assertNotIn(b'\r\n', SW.read_bytes(), 'sw.js يجب أن يبقى LF')

    def test_build_is_computed_not_handwritten(self):
        match = re.search(r"var BUILD = '([0-9a-f]{8})';", sw_text())
        self.assertIsNotNone(match, 'BUILD غائب أو ليس ثمانية أرقام ست عشرية')
        self.assertEqual(match.group(1), expected_build(),
                         'sw.js غير مخبوز: شغّل stamp_service_worker()')

    def test_precache_matches_the_files_on_disk(self):
        match = re.search(r"var PRECACHE = \[(.*?)\];", sw_text(), re.S)
        self.assertIsNotNone(match)
        listed = re.findall(r'"([^"]+)"', match.group(1))
        self.assertEqual(listed, publish_lesson.service_worker_precache(),
                         'قائمة القشرة في sw.js تخلّفت عن الملفات: أعد الختم')

    def test_every_precached_path_exists(self):
        match = re.search(r"var PRECACHE = \[(.*?)\];", sw_text(), re.S)
        listed = re.findall(r'"([^"]+)"', match.group(1))
        self.assertTrue(listed)
        for url in listed:
            path = url.split('?')[0]
            if path.endswith('/'):
                path += 'index.html'
            self.assertTrue((ROOT / path.lstrip('/')).is_file(), 'مسار مفقود: %s' % url)

    def test_shell_cache_is_versioned_and_content_cache_is_not(self):
        text = sw_text()
        self.assertIn("var SHELL_CACHE = 'parmaga-shell-' + BUILD;", text,
                      'كاش القشرة يجب أن يحمل بصمة البناء')
        self.assertIn("var CONTENT_CACHE = 'parmaga-content-v1';", text,
                      'كاش المحتوى يجب ألا يحمل بصمة البناء، وإلا محا النشر كل درس منزَّل')
        activate = text.split("self.addEventListener('activate'")[1].split('});')[0]
        self.assertIn('key === CONTENT_CACHE', activate,
                      'activate لا يستثني كاش المحتوى من الحذف')
        self.assertIn("key.indexOf('parmaga-shell-') === 0", activate,
                      'activate لا يحذف قشرة البناء السابق')
        self.assertIn('/^parmaga-[0-9a-f]{8}$/', activate,
                      'activate لا يحذف كاشات النظام القديم المدمجة مرة واحدة')

    def test_audio_cap_is_declared_and_enforced(self):
        text = sw_text()
        self.assertIn('var AUDIO_CAP = 60 * 1024 * 1024;', text)
        self.assertIn('async function evict(', text, 'لا قصّ عند السقف')
        self.assertIn('await sweep(index, keep)', text,
                      'لا كنس لما نزل في منتصف الطريق')
        self.assertIn('await writeIndex(index);', text,
                      'الفهرس لا يُكتب مع كل ملف، فانقطاع منتصف الطريق يضيّع الحساب')
        self.assertIn('function withIndex(', text,
                      'لا قفل على الفهرس، فتبويبان يتشابكان')

    def test_narration_index_and_timelines_are_prefetched_and_cached(self):
        reg = REGISTER.read_bytes().decode('utf-8')
        for name in ('manifest.json', 'timeline-ar.json', 'timeline-en.json'):
            self.assertIn("add(base + '%s'" % name, reg,
                          'فهرس السرد أو خط الزمن ليس في قائمة التخزين: الدرس صامت بلا اتصال')
        self.assertIn('|json)', sw_text(),
                      'صيغة json ليست في STATIC_RE، فطلبها وقت التشغيل لا يُخدَم من الكاش')

    def test_range_requests_are_answered_206_from_cache(self):
        text = sw_text()
        self.assertIn('async function rangedFromCached(', text)
        self.assertIn('status: 206', text, 'لا ردّ 206 على Range، فالقفز داخل المقطع يعيد من أوله')
        self.assertIn("headers.set('content-range'", text)
        self.assertIn('status: 416', text, 'لا ردّ 416 على مدى غير قابل للتحقيق')
        self.assertIn("if (response && response.status === 200)", text,
                      'الردّ 206 من الشبكة قد يُخزَّن، فيصير الملف ناقصًا في الكاش')
        self.assertIn('function withAcceptRanges(', text,
                      'المخزَّن بلا Accept-Ranges، فلا قفز أصلًا')

    def test_navigation_is_network_first_with_a_timeout(self):
        text = sw_text()
        self.assertIn("request.mode === 'navigate'", text)
        self.assertIn('respondWith(networkFirst(request))', text)
        self.assertIn('var NAV_TIMEOUT_MS = 3000;', text,
                      'بلا مهلة، شبكة تقبل ولا تجيب تُجلس الطالب أمام صفحة فارغة')
        body = text.split('async function networkFirst')[1].split('async function cacheFirst')[0]
        self.assertIn('Promise.race', body)
        self.assertIn('timeoutAfter(NAV_TIMEOUT_MS)', body)

    def test_new_worker_takes_over_immediately(self):
        text = sw_text()
        self.assertIn('self.skipWaiting()', text,
                      'بلا skipWaiting يبقى العامل القديم يخدم الصفحات المفتوحة بعد النشر')
        self.assertIn('self.clients.claim()', text,
                      'بلا claim لا يستلم العامل الجديد الصفحات المفتوحة')

    def test_webp_is_in_the_static_matcher(self):
        self.assertIn('webp', static_re(),
                      'webp ليست في STATIC_RE، فطلبها وقت التشغيل لا يُخدَم من الكاش')
        self.assertIn('json', static_re())

    def test_ad_renditions_are_precached_exactly_as_the_page_selects_them(self):
        listed = [url for url in publish_lesson.service_worker_precache()
                  if url.endswith('.webp')]
        self.assertEqual(sorted(listed), page_ad_renditions(),
                         'قائمة القشرة لا تطابق مقاسات <picture> في الرئيسة: '
                         'الرئيسة بلا صورة إعلان بلا اتصال')

    def test_png_fallback_is_not_precached(self):
        self.assertNotIn(AD_PNG, publish_lesson.service_worker_precache(),
                         'الـPNG الاحتياطي 793 ك.ب لا يُحمَّل مسبقًا: ستة أضعاف '
                         'المقاسات الثلاثة، وpng في STATIC_RE يخزّنه في أول زيارة')

    def test_build_fingerprint_covers_the_ad_renditions(self):
        full = expected_build()
        original = publish_lesson.SW_AD_IMAGES
        try:
            publish_lesson.SW_AD_IMAGES = original[:-1]
            without_last = publish_lesson.service_worker_build()
        finally:
            publish_lesson.SW_AD_IMAGES = original
        self.assertNotEqual(full, without_last,
                            'بايتات صورة الإعلان ليست في بصمة البناء، فتبديل الصورة '
                            'لا يُنشئ قشرة جديدة وتبقى القديمة تُخدَم أبدًا')

    def test_offline_fallback_exists_and_is_cached(self):
        self.assertTrue(OFFLINE.is_file())
        self.assertIn("var OFFLINE_URL = '/offline.html';", sw_text())
        self.assertIn('لا اتصال الآن', OFFLINE.read_bytes().decode('utf-8'))

    def test_kill_switch_is_permanent(self):
        text = REGISTER.read_bytes().decode('utf-8')
        self.assertIn("var OFF_KEY = 'pg-sw-off';", text)
        self.assertIn('window.parmagaUnregisterWorker = function', text)
        self.assertIn('window.parmagaEnableWorker = function', text)
        self.assertIn('if (off()) { return; }', text,
                      'الراية لا تمنع التسجيل، فمفتاح الإيقاف يعمل لمرة واحدة فقط')
        guard = text.index('if (off()) { return; }')
        register = text.index("navigator.serviceWorker.register(workerUrl()")
        self.assertLess(guard, register, 'الفحص يجب أن يسبق التسجيل')

    def test_critical_css_hash_matches_precache_and_every_page(self):
        """بصمة CSS واحدة في CRITICAL وPRECACHE وكل صفحة، أو يفشل هذا الاختبار باسمه.

        العيب الذي جاء هذا الاختبار له: الختم كان يكتب BUILD وPRECACHE وحدهما،
        فبقي مدخل CSS في CRITICAL على بصمة قديمة أبدًا. التركيب يطلب الورقة
        مرتين بمفتاحين مختلفين، ويبقى مفتاح ميت في الكاش، ولا يفشل شيء لأن
        المضيف يجيب 200 لأي استعلام. فالحارس يقارن الثلاثة معًا، ويقارنها
        بالملف نفسه، لا ببعضها فقط.
        """
        critical = re.search(r"var CRITICAL = \[([^\]]*)\];", sw_text(), re.S)
        self.assertIsNotNone(critical, 'CRITICAL غائب من sw.js')
        critical_css = re.findall(r'/assets/css/parmaga\.css\?v=([0-9a-f]+)', critical.group(1))
        self.assertEqual(len(critical_css), 1,
                         'CRITICAL يحمل %d مدخل CSS بدل واحد: %s'
                         % (len(critical_css), critical_css))

        precache = re.search(r"var PRECACHE = \[(.*?)\];", sw_text(), re.S)
        precache_css = re.findall(r'/assets/css/parmaga\.css\?v=([0-9a-f]+)', precache.group(1))
        self.assertEqual(len(precache_css), 1, 'PRECACHE يحمل %d مدخل CSS' % len(precache_css))

        self.assertEqual(
            critical_css[0], precache_css[0],
            'بصمة CSS في CRITICAL (%s) تخالف بصمة PRECACHE (%s): الختم لا يكتب CRITICAL'
            % (critical_css[0], precache_css[0]))

        actual = hashlib.sha256((ROOT / 'assets' / 'css' / 'parmaga.css').read_bytes()).hexdigest()[:8]
        self.assertEqual(
            critical_css[0], actual,
            'بصمة CSS في CRITICAL (%s) ليست بصمة الورقة الحالية (%s)'
            % (critical_css[0], actual))

        stale = []
        for page in pages():
            html = page.read_bytes().decode('utf-8')
            for stamp in re.findall(r'/assets/css/parmaga\.css\?v=([0-9a-f]+)', html):
                if stamp != critical_css[0]:
                    stale.append('%s:%s' % (page.relative_to(ROOT), stamp))
        self.assertEqual(stale, [],
                         'صفحات تحمل بصمة CSS غير التي في CRITICAL: %s' % stale)

    def test_stamp_rewrites_the_css_entry_inside_critical(self):
        """الختم نفسه يُصلح CRITICAL، فلا يعود الافتراق ولو بأيدٍ أخرى."""
        stale = 'var CRITICAL = ["/", "/offline.html", "/assets/css/parmaga.css?v=deadbeef"];'
        precache = ['/assets/css/parmaga.css?v=0badf00d']
        out = publish_lesson.stamp_critical(stale, precache)
        self.assertIn('/assets/css/parmaga.css?v=0badf00d', out,
                      'الختم لم يكتب بصمة PRECACHE داخل CRITICAL')
        self.assertNotIn('deadbeef', out, 'بصمة قديمة بقيت في CRITICAL بعد الختم')
        self.assertIn('"/offline.html"', out, 'الختم أضاع عضوًا غير CSS من CRITICAL')

    def test_every_page_carries_the_build_stamp(self):
        build = expected_build()
        missing = []
        for page in pages():
            html = page.read_bytes().decode('utf-8')
            if 'data-sw-build="%s"' % build not in html:
                missing.append(str(page.relative_to(ROOT)))
        self.assertEqual(missing, [], 'صفحات بلا بصمة عامل حديثة: %s' % missing)

    def test_register_uses_the_build_hash_and_keeps_the_plain_url(self):
        text = REGISTER.read_bytes().decode('utf-8')
        self.assertIn("return '/sw.js?v=' + build;", text,
                      'التسجيل لا يحمل بصمة البناء، فيبقى العامل القديم على الحافة')
        self.assertIn("return '/sw.js';", text,
                      'لا مسار احتياطي إلى /sw.js بلا بصمة')

    def test_registration_never_uses_the_http_cache(self):
        text = REGISTER.read_bytes().decode('utf-8')
        self.assertIn("updateViaCache: 'none'", text,
                      'التسجيل بلا updateViaCache none، فيمكن أن يخدم كاش HTTP عاملاً قديمًا')

    def test_every_page_registers_the_worker(self):
        missing = []
        for page in pages():
            html = page.read_bytes().decode('utf-8')
            if '/assets/js/sw-register.js' not in html:
                missing.append(str(page.relative_to(ROOT)))
        self.assertEqual(missing, [], 'صفحات بلا تسجيل عامل الخدمة: %s' % missing)


if __name__ == '__main__':
    unittest.main()
