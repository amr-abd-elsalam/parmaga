"""عقد سلوك مقبض البورد في متصفح حقيقي.

الاختبارات النصية الثلاثة في `test_lesson_board_contract` تقرأ المصدر؛ هذا
الاختبار يشغّل الشريط فعليًا في متصفح الصورة عبر `tools/browser_baseline.py`
بأعلام CLI وحدها (ADR-0015 §4: بلا CDP وبلا عميل WebSocket وبلا حزمة خارجية)،
ويقرأ النتيجة من DOM الصفحة بعد `--dump-dom`.

بلا متصفح في الصورة يُتخطّى بدل أن يفشل: الغياب ليس دليل عيب.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import browser_baseline  # noqa: E402  (path is prepared immediately above)

SELFCHECK_PATH = "/tools/_board_rail_selfcheck.html"
RESULT_RE = re.compile(r'<pre id="selfcheck"[^>]*>(.*?)</pre>', re.S)
BROWSER, BROWSER_SOURCE = browser_baseline.find_browser()


@unittest.skipUnless(BROWSER, "لا متصفح في الصورة — السلوك يُقاس حيث يوجد متصفح")
class TestBoardRailInBrowser(unittest.TestCase):
    """الشريط يُفتح مطويًا، ويُفتح بلمسة، ولا يُطوى تحت التركيز، ويعيده."""

    @classmethod
    def setUpClass(cls):
        cls.httpd = browser_baseline.start_server(REPO_ROOT)
        port = cls.httpd.server_address[1]
        cls.url = "http://127.0.0.1:%d%s" % (port, SELFCHECK_PATH)
        cls.profile = tempfile.mkdtemp(prefix="parmaga-selfcheck-")
        cmd = [
            BROWSER,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--user-data-dir=" + cls.profile,
            # المؤقّت 6s يُعاد تسليحه مرة، والزمن الافتراضي يقصّر الانتظار.
            "--virtual-time-budget=30000",
            "--dump-dom",
            cls.url,
        ]
        proc = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120
        )
        cls.exit_code = proc.returncode
        cls.dom = proc.stdout.decode("utf-8", "replace")
        cls.stderr_tail = proc.stderr.decode("utf-8", "replace")[-400:]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        import shutil

        shutil.rmtree(cls.profile, ignore_errors=True)

    def result_text(self):
        match = RESULT_RE.search(self.dom)
        self.assertIsNotNone(match, "no selfcheck block in the dumped DOM")
        return match.group(1).strip()

    def test_the_page_ran_to_completion(self):
        self.assertEqual(0, self.exit_code, self.stderr_tail)
        text = self.result_text()
        self.assertNotEqual("RUNNING", text, "the scenario did not finish")

    def test_every_assertion_passes(self):
        text = self.result_text()
        failures = [line for line in text.splitlines() if line.startswith("FAIL:")]
        self.assertEqual([], failures)
        passes = [line for line in text.splitlines() if line.startswith("PASS:")]
        self.assertGreaterEqual(len(passes), 12, text)

    def test_the_focus_contract_is_among_the_passes(self):
        text = self.result_text()
        self.assertIn("PASS: the rail is a named group", text)
        self.assertIn("PASS: the panel holds seven tools, hide and close", text)
        self.assertIn("PASS: the manual hide button exists and is named", text)
        self.assertIn("PASS: the hide button collapses the rail", text)
        self.assertIn("PASS: the idle timer collapses the rail to the edge tab", text)
        self.assertIn("PASS: the tab is a 24px strip on the edge", text)
        self.assertIn("PASS: tapping the tab brings the rail back", text)
        self.assertIn("PASS: picking a tool keeps the rail out", text)
        self.assertIn("PASS: the first pointerdown on the canvas collapses the rail", text)
        self.assertIn("PASS: the bar stays reachable while the board is open", text)
        self.assertIn("PASS: the board close button clears the bar", text)
        self.assertIn("PASS: Escape closes the board", text)


if __name__ == "__main__":
    unittest.main()
