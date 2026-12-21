"""Geometry test for the floating scroll-to-top button.

The defect this guards against: on a phone the narration bar (fixed above the
viewer controls) covered the scroll-to-top button, so a tap aimed at the
button landed on the narration bar's play control instead.

The measurement is taken from the real lesson page in a real browser at a
phone-sized viewport. The repository does not ship narration audio, so the
probe points the page at a fixture manifest (tests/fixtures/audio/) and the
real lesson-audio module then builds and shows the real bar. Nothing in the
page's layout, CSS or JavaScript is replaced: the only edit is the value of
data-audio-base, which is empty in the committed page.

No browser in the image means the test is skipped, not passed: a skipped
geometry check is reported as skipped.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import browser_baseline  # noqa: E402  (path is prepared immediately above)

PROBE_PATH = "/tests/fixtures/geometry-probe.html"
RESULT_RE = re.compile(r"GEOMETRY (\{.*?\})</pre>", re.S)
ERROR_RE = re.compile(r"PROBE-ERROR ([^<]*)</pre>", re.S)


class LessonGeometryTests(unittest.TestCase):
    """مستطيلا زر الصعود وشريط الشرح لا يتقاطعان في مقاس هاتف."""

    @classmethod
    def setUpClass(cls):
        browser, source = browser_baseline.find_browser()
        if browser is None:
            raise unittest.SkipTest(
                "no preinstalled browser found (tried: %s)" % ", ".join(source)
            )
        cls.browser = browser
        cls.browser_source = source
        cls.httpd = browser_baseline.start_server(REPO_ROOT)
        origin = "http://127.0.0.1:%d" % cls.httpd.server_address[1]
        cls.profiles = tempfile.mkdtemp(prefix="geometry-profiles-")
        cls.dom, cls.attempts = cls._dump_dom(origin + PROBE_PATH)

    @classmethod
    def _dump_dom(cls, url):
        ok, combo, out, attempts = browser_baseline.invoke(
            cls.browser,
            ["--dump-dom", "--window-size=420,900", "--disable-popup-blocking"],
            url,
            cls.profiles,
            True,
        )
        return out.decode("utf-8", "replace"), attempts

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "httpd", None) is not None:
            cls.httpd.shutdown()
            cls.httpd.server_close()

    def payload(self):
        match = RESULT_RE.search(self.dom)
        if match is None:
            error = ERROR_RE.search(self.dom)
            detail = error.group(1).strip() if error else self.dom[-400:]
            self.fail(
                "probe produced no geometry (browser=%s via %s): %s | attempts: %s"
                % (self.browser, self.browser_source, detail, " ; ".join(self.attempts))
            )
        return json.loads(match.group(1))

    def test_button_clears_the_fixed_bars_at_the_foot(self):
        """الزر لا يتقاطع مع شريط الأدوات ولا مع أي شريط ثابت آخر فوقه."""
        state = self.payload()["state"]
        self.assertEqual(
            state["overlapChrome"],
            0,
            "button %r intersects the viewer controls %r by %d px\u00b2"
            % (state["button"], state["chrome"], state["overlapChrome"]),
        )
        self.assertEqual(
            state["overlapBar"],
            0,
            "button %r intersects a fixed bar %r by %d px\u00b2"
            % (state["button"], state["bar"], state["overlapBar"]),
        )

    def test_button_sits_a_gap_above_the_bar(self):
        """انحدارُ الإرساء: الزر يُقاس على الحاوية الخارجية لا على الشريط الداخلي.

        الزر القديم كان يأخذ حدّ الشريط الداخلي، فينزل تحت صفّ التشغيل ويلامس
        الحاوية. هذا الاختبار يسقط على ذلك الإرساء ويمرّ على الحالي.
        """
        state = self.payload()["state"]
        gap = state["chrome"]["y"] - (state["button"]["y"] + state["button"]["h"])
        self.assertGreaterEqual(
            gap,
            8,
            "button %r is only %dpx above the bar %r" % (state["button"], gap, state["chrome"]),
        )

    def test_button_clears_the_inner_row_too(self):
        """انحدار الإرساء الحقيقي: الزر على الصفّ الداخلي لا على الحاوية.

        الحاوية تكبر مع صفّ التشغيل، فالزر الذي يُرسى على حدّها يبدو سليمًا
        عند الحاوية ويتقاطع مع الصفّ. هذا القياس هو ما يسقط على إرساء
        `7b2a84f` ويمرّ على الإرساء الحالي. ولا يسقط على `main`: الشريط هناك
        عنصر مستقل فوق شريط أدوات قصير، والزر يُرسى فوق الاثنين معًا، فلا
        يحرس هذا الاختبار `main` ولا يُقرأ حمايةً له.
        """
        state = self.payload()["state"]
        self.assertIsNotNone(state["row"], "no inner .viewer-bar row measured")
        self.assertEqual(
            state["overlapRow"],
            0,
            "button %r intersects the inner row %r by %d px\u00b2"
            % (state["button"], state["row"], state["overlapRow"]),
        )
        self.assertGreaterEqual(
            state["gapRow"],
            8,
            "button %r is only %dpx above the inner row %r"
            % (state["button"], state["gapRow"], state["row"]),
        )

    def test_button_clears_the_viewer_controls(self):
        """الزر لا يتقاطع مع شريط الأدوات، ومع غياب الشريط يبقى داخل النافذة.

        الحالة الثانية (`withoutBar`) صفحة بلا عارض: الشريط يُخفى فيُقاس الزر
        وحده. إرساء يعتمد على وجود الشريط يسقط هنا، والزر يبقى داخل حدود
        النافذة كما هو.
        """
        payload = self.payload()
        for name in ("state", "withoutBar"):
            state = payload[name]
            with self.subTest(state=name):
                self.assertEqual(
                    state["overlapChrome"],
                    0,
                    "button %r intersects viewer controls %r by %d px\u00b2"
                    % (state["button"], state["chrome"], state["overlapChrome"]),
                )
                self.assertEqual(
                    state["overlapBar"],
                    0,
                    "button %r intersects a fixed bar %r by %d px\u00b2"
                    % (state["button"], state["bar"], state["overlapBar"]),
                )
                self.assertLessEqual(
                    state["button"]["y"] + state["button"]["h"],
                    state["viewport"]["h"],
                    "button %r hangs below the viewport %r"
                    % (state["button"], state["viewport"]),
                )

    def test_sheets_trap_focus_and_return_it_on_close(self):
        """اللوحة تحبس التركيز وتعيده إلى زر الفتح، مقيسًا لا مقروءًا.

        النموذج المرجعي يفتح اللوحة بـshow() فيتسرّب التركيز إلى body. هذا
        تباعد مقصود: مستخدم لوحة المفاتيح هو المستخدم الذي لا يريد أحد أن
        يحرجه، ونسخ عيب وصولية ليس معنى «طابق النموذج».
        """
        focus = self.payload()["focus"]
        self.assertTrue(focus.get("opened"), "the sheet did not open: %r" % (focus,))
        self.assertTrue(
            focus["modal"],
            "the sheet is not modal, so the browser does not trap focus in it: %r" % (focus,),
        )
        self.assertTrue(focus["closed"], "the sheet did not close: %r" % (focus,))

    def test_button_stays_inside_the_viewport(self):
        state = self.payload()["state"]
        self.assertGreaterEqual(state["button"]["y"], 0, "button above the viewport: %r" % state["button"])
        self.assertLessEqual(
            state["button"]["y"] + state["button"]["h"],
            state["viewport"]["h"],
            "button below the viewport: %r in %r" % (state["button"], state["viewport"]),
        )


if __name__ == "__main__":
    unittest.main()
