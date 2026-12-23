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
AUDIO_CAP = 60 * 1024 * 1024


def sw_text():
    return SW.read_bytes().decode('utf-8')


def expected_build():
    """من الدالة نفسها التي يبني بها الختم، لا نسخة ثانية قد تتخلّف."""
    return publish_lesson.service_worker_build()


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

    def test_cache_name_is_derived_from_build(self):
        self.assertIn("var CACHE = 'parmaga-' + BUILD;", sw_text())

    def test_audio_cap_is_declared_and_enforced(self):
        text = sw_text()
        self.assertIn('var AUDIO_CAP = 60 * 1024 * 1024;', text)
        self.assertIn('enforceCap', text)
        self.assertIn("key.indexOf('parmaga-') === 0 && key !== CACHE", text,
                      'الكاشات القديمة لا تُمسح في activate')

    def test_navigation_is_network_first(self):
        text = sw_text()
        self.assertIn("request.mode === 'navigate'", text)
        self.assertIn('respondWith(networkFirst(request))', text)
        body = text.split('async function networkFirst')[1].split('async function cacheFirst')[0]
        self.assertLess(body.index('await fetch(request)'), body.index('cache.match'),
                        'الشبكة يجب أن تُطلب قبل الكاش في التنقل')

    def test_new_worker_takes_over_immediately(self):
        text = sw_text()
        self.assertIn('self.skipWaiting()', text,
                      'بلا skipWaiting يبقى العامل القديم يخدم الصفحات المفتوحة بعد النشر')
        self.assertIn('self.clients.claim()', text,
                      'بلا claim لا يستلم العامل الجديد الصفحات المفتوحة')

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
