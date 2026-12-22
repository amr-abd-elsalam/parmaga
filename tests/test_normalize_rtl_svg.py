"""Tests for tools/normalize_rtl_svg.py: one <text> per RTL line, nothing else moved.

The page SVGs are served as images, and iOS WebKit re-runs bidi over a paragraph
made of several dy-shifted tspans. The normaliser gives every line its own <text>
with an explicit y so each line is shaped on its own; these tests hold that it
splits exactly the line boundaries, keeps runs that share a line together, and
changes nothing else.
"""

from __future__ import annotations

import os
import sys
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import normalize_rtl_svg  # noqa: E402

PARAGRAPH = (
    '<text x="935" y="634" direction="rtl" unicode-bidi="plaintext" text-anchor="start" '
    'font-size="30" font-weight="bold" fill="#17457f">'
    '<tspan x="935" dy="0">لا توجد تقنية واحدة تحمينا؛ الأمان طبقات،</tspan>'
    '<tspan x="935" dy="40">وكل طبقة تجيب عن سؤال مختلف.</tspan>'
    '</text>'
)

INLINE_RUNS = (
    '<text x="467" y="1114" direction="rtl" unicode-bidi="plaintext" text-anchor="start" font-size="30">'
    '<tspan font-weight="bold" fill="#c0392b">التوقيع:</tspan><tspan> حتى بعد الحفظ</tspan>'
    '</text>'
)


class NormalizeTest(unittest.TestCase):
    def test_each_line_becomes_its_own_text_with_its_own_y(self):
        out = normalize_rtl_svg.normalize(PARAGRAPH)
        texts = out.split("</text>")
        self.assertEqual(out.count("<text"), 2, out)
        self.assertIn('y="634"', out)
        self.assertIn('y="674"', out)
        self.assertIn("لا توجد تقنية واحدة تحمينا؛ الأمان طبقات،", out)
        self.assertIn("وكل طبقة تجيب عن سؤال مختلف.", out)
        self.assertNotIn('dy="40"', out)

    def test_runs_that_share_a_line_stay_together(self):
        out = normalize_rtl_svg.normalize(INLINE_RUNS)
        self.assertEqual(out.count("<text"), 1, out)
        self.assertIn("التوقيع:", out)
        self.assertIn("حتى بعد الحفظ", out)

    def test_output_is_valid_xml(self):
        svg = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350">'
               + PARAGRAPH + INLINE_RUNS + '</svg>')
        ET.fromstring(normalize_rtl_svg.normalize(svg))

    def test_normalising_twice_changes_nothing_more(self):
        once = normalize_rtl_svg.normalize(PARAGRAPH + INLINE_RUNS)
        self.assertEqual(normalize_rtl_svg.normalize(once), once)

    def test_ltr_text_is_left_alone(self):
        ltr = ('<text x="120" y="200" direction="ltr" font-size="29">'
               '<tspan x="120" dy="0">Encryption</tspan><tspan x="120" dy="40">at rest</tspan></text>')
        self.assertEqual(normalize_rtl_svg.normalize(ltr), ltr)


if __name__ == "__main__":
    unittest.main()
