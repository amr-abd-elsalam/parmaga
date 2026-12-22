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
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import build_sitemap  # noqa: E402
import publish_lesson  # noqa: E402

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def site_pages():
    """كل صفحة HTML على القرص، بالمسار المطلق، دون الأدوات والأصول."""
    found = []
    for current, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in build_sitemap.SKIP_DIRS]
        if "index.html" in files:
            found.append(os.path.join(current, "index.html"))
    return sorted(found)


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

class FooterYearTest(unittest.TestCase):
    """سنة الحقوق في التذييل تُقرأ من الصفحة، ولا تتأخر عن السنة الجارية.

    الحدّ الذي لا يُتجاوز: في أول أيام يناير تكون كل صفحة متأخرة بيوم واحد، وفحص
    يُفشل كل طلب دمج لا علاقة له بالسنة في أول يناير فحصٌ يُعطَّل بعد أسبوع. فمن
    1 يناير إلى GRACE_DAYS تُطبع ملاحظة ويمرّ الفحص، ومن بعدها يفشل. والسنة
    المتقدّمة مسموحة: تدوين 2027 في ديسمبر سلوك مقصود لا خطأ.
    """

    GRACE_DAYS = 7

    def pages(self):
        return site_pages()

    def footer_years(self):
        years = {}
        for path in self.pages():
            rel = os.path.relpath(path, REPO_ROOT)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            match = re.search(r"<footer class=\"site-footer\">.*?<p>(\d{4}) ©", text, re.S)
            if match:
                years[rel] = int(match.group(1))
        return years

    def test_every_page_that_has_a_footer_agrees_on_the_year(self):
        years = self.footer_years()
        self.assertTrue(years, "no page carries a footer")
        distinct = sorted(set(years.values()))
        self.assertEqual(len(distinct), 1,
                         "footer years disagree: %s" % {y: [p for p, v in years.items() if v == y]
                                                       for y in distinct})

    def test_the_footer_year_is_not_behind_the_current_year(self):
        years = self.footer_years()
        if not years:
            self.skipTest("no footer in the tree")
        year = max(years.values())
        today = datetime.date.today()
        if year >= today.year:
            return
        grace_end = datetime.date(today.year, 1, 1) + datetime.timedelta(days=self.GRACE_DAYS)
        if today < grace_end:
            print("footer year %d is behind %d, inside the %d-day January grace window"
                  % (year, today.year, self.GRACE_DAYS))
            return
        self.fail("footer year is %d but the year is %d; roll the footer" % (year, today.year))

class PageMetadataTest(unittest.TestCase):
    """كل صفحة على القرص تحمل عنوانها ووصفها، ولا يتكرر أي منهما.

    الفحص بتحليل HTML لا بمطابقة سطر: صفحة الشروط تكتب وسم الوصف على ثلاثة
    أسطر، ومطابقة سطر واحد حسبتها بلا وصف وأعطت تقريرًا خاطئًا.
    """

    def parse(self, path):
        class Collector(HTMLParser):
            def __init__(self):
                super().__init__()
                self.description = None
                self.canonical = None
                self.title = None
                self.jsonld = 0
                self.h1 = 0
                self._in_title = False

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == "meta" and values.get("name") == "description":
                    self.description = values.get("content")
                if tag == "link" and values.get("rel") == "canonical":
                    self.canonical = values.get("href")
                if tag == "script" and values.get("type") == "application/ld+json":
                    self.jsonld += 1
                if tag == "h1":
                    self.h1 += 1
                if tag == "title":
                    self._in_title = True

            def handle_endtag(self, tag):
                if tag == "title":
                    self._in_title = False

            def handle_data(self, data):
                if self._in_title:
                    self.title = (self.title or "") + data.strip()

        with open(path, encoding="utf-8") as handle:
            collector = Collector()
            collector.feed(handle.read())
        return collector

    def test_every_page_has_a_title_and_a_description(self):
        missing = []
        for path in site_pages():
            parsed = self.parse(path)
            rel = os.path.relpath(path, REPO_ROOT)
            if not parsed.title:
                missing.append("title: " + rel)
            if not parsed.description:
                missing.append("description: " + rel)
        self.assertEqual(missing, [])

    def test_titles_and_descriptions_are_unique(self):
        titles, descriptions = {}, {}
        for path in site_pages():
            parsed = self.parse(path)
            rel = os.path.relpath(path, REPO_ROOT)
            titles.setdefault(parsed.title, []).append(rel)
            descriptions.setdefault(parsed.description, []).append(rel)
        duplicates = [where for where in list(titles.values()) + list(descriptions.values())
                      if len(where) > 1]
        self.assertEqual(duplicates, [])

    def test_every_page_has_one_h1_a_canonical_and_a_schema_block(self):
        broken = []
        for path in site_pages():
            parsed = self.parse(path)
            rel = os.path.relpath(path, REPO_ROOT)
            if parsed.h1 != 1:
                broken.append("%s has %d h1" % (rel, parsed.h1))
            if not parsed.canonical or not parsed.canonical.endswith("/"):
                broken.append("%s canonical is %r" % (rel, parsed.canonical))
            if parsed.jsonld < 1:
                broken.append("%s has no JSON-LD" % rel)
        self.assertEqual(broken, [])

class TermsCrumbTest(unittest.TestCase):
    """صفحة الشروط تحمل مسار التصفح نفسه الذي في الفهارس، لا رابطًا خاصًّا بها."""

    def setUp(self):
        self.path = os.path.join(REPO_ROOT, "terms", "index.html")
        with open(self.path, encoding="utf-8") as handle:
            self.text = handle.read()

    def test_terms_page_carries_the_hub_crumb(self):
        self.assertIn('class="hub-crumb"', self.text)
        self.assertNotIn("terms-nav", self.text)

    def test_crumb_has_one_link_home_and_a_current_item_that_is_not_a_link(self):
        block = self.text.split('class="hub-crumb"', 1)[1].split("</nav>", 1)[0]
        self.assertEqual(block.count("<a "), 1, block)
        self.assertIn('href="/"', block)
        current = block.split('aria-current="page"', 1)[1]
        self.assertTrue(current.lstrip().startswith(">"), current[:40])
        self.assertNotIn("<a", current.split("</li>", 1)[0])

