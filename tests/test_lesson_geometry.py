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

    def test_narration_bar_covers_no_part_of_the_button(self):
        with_bar = self.payload()["withBar"]
        self.assertFalse(with_bar["barHidden"], "narration bar did not render")
        self.assertGreater(with_bar["bar"]["h"], 0, "narration bar has no height")
        self.assertEqual(
            with_bar["overlapBar"],
            0,
            "button %r intersects narration bar %r by %d px²"
            % (with_bar["button"], with_bar["bar"], with_bar["overlapBar"]),
        )

    def test_button_clears_the_viewer_controls(self):
        for name in ("withBar", "withoutBar"):
            state = self.payload()[name]
            with self.subTest(state=name):
                self.assertEqual(
                    state["overlapChrome"],
                    0,
                    "button %r intersects viewer controls %r by %d px²"
                    % (state["button"], state["chrome"], state["overlapChrome"]),
                )

    def test_button_stays_inside_the_viewport(self):
        for name in ("withBar", "withoutBar"):
            state = self.payload()[name]
            with self.subTest(state=name):
                button = state["button"]
                self.assertGreaterEqual(button["y"], 0, "button above the viewport: %r" % button)
                self.assertLessEqual(
                    button["y"] + button["h"],
                    state["viewport"]["h"],
                    "button below the viewport: %r in %r" % (button, state["viewport"]),
                )


if __name__ == "__main__":
    unittest.main()
