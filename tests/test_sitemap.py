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
import subprocess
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


class NoindexPageTest(unittest.TestCase):
    """صفحة noindex تخرج من الخريطة بالوسم الذي في الصفحة، لا بقائمة استثناءات.

    القاعدة واحدة في المكانين: من يضع الوسم في الصفحة يُخرجها من الخريطة، ومن
    يرفعه يُدخلها. فلا قائمتان تتباعدان، ولا صفحة تُفهرس وهي تقول إنها ليست
    للفهرسة.
    """

    NOINDEX = ('<html><head><meta name="robots" content="noindex">'
               '<title>x</title></head><body><h1>x</h1></body></html>')

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="sitemap-noindex-")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _urls(self, expected):
        return [url.replace(build_sitemap.BASE_URL, "") for url in
                re.findall(r"<loc>([^<]*)</loc>", expected)]

    def test_a_noindex_page_is_left_out_of_the_sitemap(self):
        page(self.root, "index.html")
        page(self.root, "hidden/index.html", self.NOINDEX)
        expected, lastmods, _notes = build_sitemap.build(self.root, "", False)
        self.assertEqual(self._urls(expected), ["/"])
        self.assertEqual([u.replace(build_sitemap.BASE_URL, "") for u in lastmods], ["/"])

    def test_the_tag_is_read_in_any_attribute_order_and_in_any_case(self):
        page(self.root, "index.html")
        page(self.root, "a/index.html", '<meta content="noindex, follow" name="robots">')
        page(self.root, "b/index.html", '<META NAME="ROBOTS" CONTENT="NOINDEX">')
        page(self.root, "c/index.html", '<meta name="robots" content="index, follow">')
        expected, _lastmods, _notes = build_sitemap.build(self.root, "", False)
        self.assertEqual(self._urls(expected), ["/", "/c/"])

    def test_an_entry_for_a_noindex_page_is_an_error(self):
        page(self.root, "index.html")
        page(self.root, "hidden/index.html", self.NOINDEX)
        today = datetime.date.today().isoformat()
        text = sitemap_text(
            "  <url>\n    <loc>https://parmaga.com/</loc>\n    <lastmod>%s</lastmod>\n  </url>" % today,
            "  <url>\n    <loc>https://parmaga.com/hidden/</loc>\n"
            "    <lastmod>%s</lastmod>\n  </url>" % today)
        problems = build_sitemap.check(self.root, text, False)
        self.assertTrue(
            any("entry for a noindex page: https://parmaga.com/hidden/" in p for p in problems),
            problems)

    def test_removing_the_tag_puts_the_page_back(self):
        page(self.root, "index.html")
        page(self.root, "later/index.html", self.NOINDEX)
        expected, _lastmods, _notes = build_sitemap.build(self.root, "", False)
        self.assertNotIn("/later/", self._urls(expected))
        page(self.root, "later/index.html", "<html><body><h1>x</h1></body></html>")
        expected, _lastmods, _notes = build_sitemap.build(self.root, "", False)
        self.assertIn("/later/", self._urls(expected))

    def test_the_term_2_page_is_indexable_and_in_the_published_sitemap(self):
        """الصفحة عادت إلى الفهرس بطلب المالك، والقاعدة تبقى جاهزة لأي صفحة تحمل الوسم."""
        rel = os.path.join("courses", "programming-ai-baccalaureate-2", "term-2", "index.html")
        self.assertFalse(build_sitemap.is_noindex(REPO_ROOT, rel))
        with open(os.path.join(REPO_ROOT, "sitemap.xml"), encoding="utf-8") as handle:
            self.assertIn("https://parmaga.com/courses/programming-ai-baccalaureate-2/term-2/",
                          handle.read())


class DirtyPageLastmodTest(unittest.TestCase):
    """تاريخ لا يُكتب لصفحة لم يتغيّر محتواها.

    هذا هو الخطأ نفسه الذي كتب 2026-12-23 لثلاث صفحات لم تُمسّ: إعادة الختم
    وحدها تجعل الصفحة معدَّلة، وكانت المعدَّلة تأخذ تاريخ اليوم. مرّ الخطأ في CI
    لأن الفحص الصارم يتخطى نفسه في نسخة سطحية، فالحماية مكانها هنا: عند كتابة
    التاريخ، وفي مستودع مؤقت تاريخه كامل بطبيعته.
    """

    COMMIT_DATE = "2020-01-02T09:00:00+02:00"
    COMMIT_DAY = "2020-01-02"
    TODAY = "2026-12-23"
    PAGE = (
        '<html><head><link rel="stylesheet" href="/assets/css/parmaga.css?v=aaaaaaaa">'
        "</head><body><h1>x</h1></body></html>"
    )

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="sitemap-dates-")
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.write_page("index.html", self.PAGE)
        self.write_page("terms/index.html", self.PAGE)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "صفحتان")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def git(self, *args):
        env = dict(
            os.environ,
            GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.com",
            GIT_AUTHOR_DATE=self.COMMIT_DATE, GIT_COMMITTER_DATE=self.COMMIT_DATE,
        )
        return subprocess.run(
            ["git"] + list(args), cwd=self.root, check=True,
            capture_output=True, text=True, env=env,
        ).stdout

    def write_page(self, rel, text):
        path = pathlib.Path(self.root, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def restamp(self, rel="index.html", version="bbbbbbbb"):
        """ما تفعله إعادة الختم: بصمة الورقة وحدها تتغيّر."""
        self.write_page(rel, self.PAGE.replace("aaaaaaaa", version))

    def test_restamp_alone_keeps_the_commit_date(self):
        self.restamp()
        date, note = build_sitemap.content_change_date(self.root, "index.html", self.TODAY)
        self.assertEqual(date, self.COMMIT_DAY, note)

    def test_restamp_alone_never_writes_today_into_the_sitemap(self):
        self.restamp("index.html")
        self.restamp("terms/index.html", "cccccccc")
        text, lastmods, _notes = build_sitemap.build(self.root, "", True)
        self.assertEqual(set(lastmods.values()), {self.COMMIT_DAY}, lastmods)
        self.assertNotIn(datetime.date.today().isoformat(), text)

    def test_clean_page_keeps_its_commit_date(self):
        date, _note = build_sitemap.content_change_date(self.root, "index.html", self.TODAY)
        self.assertEqual(date, self.COMMIT_DAY)

    def test_real_edit_in_the_worktree_dates_today(self):
        self.write_page("index.html", self.PAGE + "\n<p>سطر جديد</p>")
        date, note = build_sitemap.content_change_date(self.root, "index.html", self.TODAY)
        self.assertEqual(date, self.TODAY, note)

    def test_staged_restamp_is_not_a_content_change_either(self):
        self.restamp()
        self.git("add", "-A")
        date, note = build_sitemap.content_change_date(self.root, "index.html", self.TODAY)
        self.assertEqual(date, self.COMMIT_DAY, note)

    def test_new_page_without_history_gets_today(self):
        self.write_page("new/index.html", self.PAGE)
        date, _note = build_sitemap.content_change_date(self.root, "new/index.html", self.TODAY)
        self.assertEqual(date, self.TODAY)

    def test_a_committed_restamp_is_not_a_content_change(self):
        self.restamp()
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "ختم جديد")
        date, note = build_sitemap.content_change_date(self.root, "index.html", self.TODAY)
        self.assertEqual(date, self.COMMIT_DAY, note)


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
    """سنة الحقوق في التذييل تساوي السنة الدراسية الجارية، بقاعدة واحدة.

    القاعدة هي `publish_lesson.academic_year_for`: سنة الامتحان، تتغيّر في
    1 سبتمبر لا في 1 يناير. والفحص يقارن كل صفحة بهذه القيمة وحدها، فلا فجوة
    بين حارس الثابت وحارس الصفحة، ولا نافذة سماح في يناير لأن لا شيء يتغيّر فيها.
    """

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
                years[rel] = match.group(1)
        return years

    def test_every_footer_prints_the_current_academic_year(self):
        years = self.footer_years()
        self.assertTrue(years, "no page carries a footer")
        expected = publish_lesson.academic_year_for(datetime.date.today())
        wrong = {page: year for page, year in years.items() if year != expected}
        self.assertEqual(
            wrong, {},
            "footers must equal the academic year %s; wrong: %s" % (expected, wrong))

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

