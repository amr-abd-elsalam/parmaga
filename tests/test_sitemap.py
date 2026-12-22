"""Tests for tools/build_sitemap.py and the lastmod the publish tool writes.

The sitemap is what search engines read; a missing lastmod, a page on disk with
no entry, or a non-canonical URL is a defect in the published surface, not a
style question. Standard library only, per ADR-0006 section 2. Nothing is
written inside the repository: every case works in a temporary directory.
"""

from __future__ import annotations

import datetime
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import build_sitemap  # noqa: E402
import publish_lesson  # noqa: E402

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def page(root, rel, text="<html><body><h1>x</h1></body></html>"):
    path = pathlib.Path(root, rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def sitemap_text(*blocks):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for block in blocks:
        lines.append(block)
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


class SitemapShapeTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="sitemap-")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_build_writes_lastmod_for_every_page(self):
        page(self.root, "index.html")
        page(self.root, "terms/index.html")
        expected, lastmods, _notes = build_sitemap.build(self.root, "", False)
        self.assertEqual(
            [u.replace(build_sitemap.BASE_URL, "") for u in lastmods],
            ["/", "/terms/"])
        for url, stamp in lastmods.items():
            self.assertRegex(stamp, DATE_RE, url)
            self.assertIn("<loc>%s</loc>" % url, expected)
            self.assertIn("<lastmod>%s</lastmod>" % stamp, expected)
        self.assertTrue(expected.endswith("</urlset>\n"))

    def test_existing_order_is_kept_and_new_pages_are_appended(self):
        page(self.root, "index.html")
        page(self.root, "b/index.html")
        page(self.root, "a/index.html")
        previous = sitemap_text("  <url>\n    <loc>https://parmaga.com/b/</loc>\n  </url>",
                                "  <url>\n    <loc>https://parmaga.com/</loc>\n  </url>")
        _expected, lastmods, _notes = build_sitemap.build(self.root, previous, False)
        order = [u.replace(build_sitemap.BASE_URL, "") for u in lastmods]
        self.assertEqual(order, ["/b/", "/", "/a/"])

    def test_missing_lastmod_is_an_error(self):
        page(self.root, "index.html")
        text = sitemap_text("  <url>\n    <loc>https://parmaga.com/</loc>\n  </url>")
        problems = build_sitemap.check(self.root, text, False)
        self.assertTrue(any("missing lastmod" in p for p in problems), problems)

    def test_page_on_disk_without_an_entry_is_an_error(self):
        page(self.root, "index.html")
        page(self.root, "courses/x/term-1/lesson-01/index.html")
        today = datetime.date.today().isoformat()
        text = sitemap_text("  <url>\n    <loc>https://parmaga.com/</loc>\n"
                            "    <lastmod>%s</lastmod>\n  </url>" % today)
        problems = build_sitemap.check(self.root, text, False)
        self.assertTrue(any("page on disk without an entry" in p for p in problems), problems)

    def test_entry_without_a_page_is_an_error(self):
        page(self.root, "index.html")
        today = datetime.date.today().isoformat()
        text = sitemap_text(
            "  <url>\n    <loc>https://parmaga.com/</loc>\n    <lastmod>%s</lastmod>\n  </url>" % today,
            "  <url>\n    <loc>https://parmaga.com/gone/</loc>\n    <lastmod>%s</lastmod>\n  </url>" % today)
        problems = build_sitemap.check(self.root, text, False)
        self.assertTrue(any("entry without a page" in p for p in problems), problems)

    def test_url_without_the_trailing_slash_is_an_error(self):
        page(self.root, "terms/index.html")
        today = datetime.date.today().isoformat()
        text = sitemap_text("  <url>\n    <loc>https://parmaga.com/terms</loc>\n"
                            "    <lastmod>%s</lastmod>\n  </url>" % today)
        problems = build_sitemap.check(self.root, text, False)
        self.assertTrue(any("canonical trailing-slash" in p for p in problems), problems)

    def test_current_file_passes_its_own_check(self):
        page(self.root, "index.html")
        today = datetime.date.today().isoformat()
        text = sitemap_text("  <url>\n    <loc>https://parmaga.com/</loc>\n"
                            "    <lastmod>%s</lastmod>\n  </url>" % today)
        pathlib.Path(self.root, "sitemap.xml").write_text(text, encoding="utf-8", newline="\n")
        self.assertEqual(build_sitemap.check(self.root, text, False), [])


class PublishedSitemapTest(unittest.TestCase):
    def test_repository_sitemap_matches_the_pages_on_disk(self):
        path = os.path.join(REPO_ROOT, "sitemap.xml")
        with open(path, encoding="utf-8", newline="") as handle:
            text = handle.read().replace("\r\n", "\n")
        complete = build_sitemap.history_is_complete(REPO_ROOT)
        if not complete:
            self.skipTest("shallow clone: lastmod dates cannot be derived from history")
        self.assertEqual(build_sitemap.check(REPO_ROOT, text, complete), [])


class PublishWritesLastmodTest(unittest.TestCase):
    def test_patched_lesson_entry_carries_a_lastmod(self):
        config = {"course": "c", "term": "term-1", "chapter": "chapter-01", "lesson": "lesson-09"}
        xml, status = publish_lesson._patch_sitemap(config, sitemap_text())
        self.assertEqual(status, "patched")
        block = xml.split("<url>", 1)[1].split("</url>", 1)[0]
        stamp = re.search(r"<lastmod>([^<]*)</lastmod>", block)
        self.assertIsNotNone(stamp, block)
        self.assertRegex(stamp.group(1), DATE_RE)
        self.assertEqual(stamp.group(1), datetime.date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
