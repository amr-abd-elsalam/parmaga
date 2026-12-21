"""Tests for tools/publish_lesson.py: HTML escaping (ADR-0024 K2) and the
first regression net for the tool (ADR-0024 K3).

Standard library only, as required by ADR-0006 section 2. Nothing is written
inside the repository: files these tests write go to temporary directories
outside it, plus the tool's own publish_all_manifest.json in the system temp dir.
"""

from __future__ import annotations

import contextlib
import html.parser
import io
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(
    REPO_ROOT, "tools", "publish_configs",
    "programming-ai-baccalaureate-2", "term-1", "chapter-01")

sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import publish_lesson  # noqa: E402  (path is prepared immediately above)

HOSTILE = "a < b && c > \"d\" 'e'"
HOSTILE_ESCAPED = "a &lt; b &amp;&amp; c &gt; &quot;d&quot; &#x27;e&#x27;"


class _LessonParser(html.parser.HTMLParser):
    """Collects what a reader sees, with character references resolved."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.alts = []
        self.items = []
        self.heads = {}
        self.meta = {}
        self._in_body = False
        self._capture = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img" and a.get("class") == "lesson-page-image":
            self.alts.append(a.get("alt"))
        elif tag == "meta" and (a.get("name") or a.get("property")):
            self.meta[a.get("name") or a.get("property")] = a.get("content")
        elif tag == "div" and a.get("class") == "transcript-body":
            self._in_body = True
        elif tag in ("title", "h1") or (tag == "p" and self._in_body):
            self._capture = tag
            self._buf = []

    def handle_endtag(self, tag):
        if self._capture is not None and tag == self._capture:
            text = "".join(self._buf)
            if tag == "p":
                self.items.append(text)
            else:
                self.heads[tag] = text
            self._capture = None
        elif tag == "div" and self._in_body:
            self._in_body = False

    def handle_data(self, data):
        if self._capture is not None:
            self._buf.append(data)


def _parse(text):
    parser = _LessonParser()
    parser.feed(text)
    parser.close()
    return parser


def _page(order, description):
    return {"order": order, "id": "page-%03d" % order, "width": "1080",
            "height": "1350", "descriptionAr": description}


def _config(title, text):
    return {
        "course": "c", "term": "t", "chapter": "ch", "lesson": "l",
        "displayNumber": "9-9", "displayTitleAr": title, "declaredPageCount": 1,
        "pages": [{"transcript": [{"lang": "en", "dir": "ltr", "text": text}]}],
    }


class RenderPageBlockEscapeTests(unittest.TestCase):
    """descriptionAr goes into alt, transcript text into <p>: both escaped."""

    def _block(self):
        config = _config("t", HOSTILE)
        return publish_lesson.render_page_block(
            _page(2, HOSTILE), config["pages"][0]["transcript"], 1, True, config)

    def test_alt_attribute_is_escaped(self):
        self.assertIn(' alt="%s">' % HOSTILE_ESCAPED, self._block())

    def test_transcript_paragraph_is_escaped(self):
        self.assertIn('<p lang="en" dir="ltr">%s</p>' % HOSTILE_ESCAPED,
                      self._block())

    def test_parser_recovers_original_text(self):
        parsed = _parse(self._block())
        self.assertEqual(parsed.alts, [HOSTILE])
        self.assertEqual(parsed.items, [HOSTILE])


class BuildHtmlEscapeTests(unittest.TestCase):
    """displayTitleAr and the meta description are escaped exactly once."""

    def _html(self):
        return publish_lesson.build_html(
            _config(HOSTILE, "x"), {"pages": [_page(1, "y")]})

    def test_raw_title_never_reaches_the_page(self):
        text = self._html()
        self.assertNotIn(HOSTILE, text)
        self.assertIn(HOSTILE_ESCAPED, text)
        self.assertNotIn("&amp;amp;", text)

    def test_parser_recovers_title_in_every_site(self):
        parsed = _parse(self._html())
        self.assertEqual(parsed.heads["title"], HOSTILE + " | Parmaga")
        self.assertEqual(parsed.heads["h1"], HOSTILE)
        self.assertEqual(parsed.meta["og:title"], HOSTILE)
        self.assertIn(HOSTILE, parsed.meta["description"])
        self.assertEqual(parsed.meta["og:description"], parsed.meta["description"])


class CommittedLessonTests(unittest.TestCase):
    """The committed pages are exactly what the tool renders from their configs."""

    def _load(self, lesson):
        config = publish_lesson.load_config(os.path.join(CONFIG_DIR, lesson + ".json"))
        manifest = publish_lesson.load_manifest(
            os.path.join(REPO_ROOT, publish_lesson.manifest_relpath_for(config)))
        path = os.path.join(REPO_ROOT, publish_lesson.lesson_html_relpath_for(config))
        with open(path, "rb") as f:
            return config, manifest, f.read()

    def _assert_regenerates(self, lesson):
        config, manifest, committed = self._load(lesson)
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "index.html")
            publish_lesson.write_with_ending(
                out, publish_lesson.build_html(config, manifest), "crlf")
            with open(out, "rb") as f:
                rendered = f.read()
        self.assertTrue(rendered == committed, "%s page differs from render" % lesson)

    def _assert_round_trip(self, lesson):
        config, _manifest, committed = self._load(lesson)
        parsed = _parse(committed.decode("utf-8"))
        self.assertEqual(parsed.alts, [p["descriptionAr"] for p in config["pages"]])
        self.assertEqual(
            parsed.items, [i["text"] for p in config["pages"] for i in p["transcript"]])

    def test_lesson_01_page_regenerates_byte_for_byte(self):
        self._assert_regenerates("lesson-01")

    def test_lesson_02_page_regenerates_byte_for_byte(self):
        self._assert_regenerates("lesson-02")

    def test_lesson_01_transcript_round_trips(self):
        self._assert_round_trip("lesson-01")

    def test_lesson_02_transcript_round_trips(self):
        self._assert_round_trip("lesson-02")


class ContextPacketTests(unittest.TestCase):
    """ADR-0025 (amends ADR-0005 section 10): every Context Packet stays under 16000 bytes with no
    SVG markup, and the committed packets are exactly what the tool renders."""

    CAP = 16000

    def _each(self):
        for root, _dirs, files in os.walk(os.path.join(REPO_ROOT, "tools", "publish_configs")):
            for name in sorted(files):
                if name.endswith(".json"):
                    config = publish_lesson.load_config(os.path.join(root, name))
                    manifest = publish_lesson.load_manifest(
                        os.path.join(REPO_ROOT, publish_lesson.manifest_relpath_for(config)))
                    yield config, publish_lesson.build_context(config, manifest)

    def test_every_context_packet_is_under_cap_without_svg(self):
        seen = 0
        for config, text in self._each():
            data = text.encode("utf-8")
            self.assertLess(len(data), self.CAP, config["lesson"])
            self.assertNotIn(b"<svg", data.lower(), config["lesson"])
            seen += 1
        self.assertGreaterEqual(seen, 2)

    def test_committed_context_regenerates_byte_for_byte(self):
        for config, text in self._each():
            path = os.path.join(REPO_ROOT, publish_lesson.context_relpath_for(config))
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "context.md")
                publish_lesson.write_with_ending(out, text, "lf")
                with open(out, "rb") as f:
                    rendered = f.read()
            with open(path, "rb") as f:
                self.assertTrue(rendered == f.read(), "%s context differs" % config["lesson"])


class ToolInventoryTests(unittest.TestCase):
    """ADR-0024, ledger contract (kha): the text-extraction tool stays outside
    the repository. A new Python tool under tools/ needs its own ADR and must be
    added to this recorded set in the same pull request."""

    RECORDED = ["browser_baseline.py", "publish_lesson.py", "verify_lesson.py"]

    def test_tools_python_files_are_the_recorded_set(self):
        base = os.path.join(REPO_ROOT, "tools")
        found = []
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in files:
                if name.endswith(".py"):
                    found.append(os.path.relpath(os.path.join(root, name), base))
        self.assertEqual(sorted(found), self.RECORDED)


class PublishedNavigationTests(unittest.TestCase):
    """Gate A: every published page carries its neighbours and the way home.

    The footer was removed and the navigation now lives in the strip above the
    lesson, so the gate checks the page itself instead of one block of generated
    markup: exactly one rel=next pointing at the next published lesson, exactly
    one rel=prev pointing at the previous one, exactly one link home, and no
    footer. The second test is the staleness check: a page left un-rendered
    after the published order changed must not still carry the old arrows.
    """

    class _Links(html.parser.HTMLParser):
        def __init__(self):
            super().__init__()
            self.links = []
            self.footers = 0

        def handle_starttag(self, tag, attrs):
            attributes = dict(attrs)
            if tag == "footer" and attributes.get("class") == "lesson-foot":
                self.footers += 1
            elif tag == "a":
                self.links.append((attributes.get("rel"), attributes.get("href")))

    @staticmethod
    def _page(root, href):
        return os.path.join(root, href[1:], "index.html")

    @staticmethod
    def _card(href, title):
        return (
            '<li class="home-lesson-card"><p class="home-lesson-title">'
            '<a class="action-link" href="%s">'
            '<span class="home-lesson-sr-title">%s. </span>'
            '<span class="home-lesson-question">سؤال الدرس</span>'
            "</a></p></li>" % (href, title)
        )

    @staticmethod
    def _hub(entries):
        """entries: [(href, title)] in published order, all in one unit."""
        return (
            '<section id="lessons"><h3>الترم الأول</h3>'
            '<h4 class="home-unit-title"><span class="home-unit-label">الوحدة الأولى:</span> وحدة</h4>'
            '<ul class="home-lesson-grid">%s</ul></section>'
            % "".join(PublishedNavigationTests._card(href, title) for href, title in entries)
        )

    def _write_page(self, root, href):
        page = self._page(root, href)
        os.makedirs(os.path.dirname(page), exist_ok=True)
        publish_lesson.write_with_ending(page, "<!doctype html>\n", "crlf")

    def _write_hub(self, root, entries):
        publish_lesson.write_with_ending(
            os.path.join(root, "index.html"), self._hub(entries), "crlf")

    def _parse(self, root, href):
        parser = self._Links()
        parser.feed(publish_lesson.read_text(self._page(root, href)))
        parser.close()
        return parser

    def test_every_published_page_carries_prev_home_next(self):
        published = publish_lesson.published_lesson_paths(REPO_ROOT)
        self.assertTrue(published)
        for index, href in enumerate(published):
            with self.subTest(href=href):
                parsed = self._parse(REPO_ROOT, href)
                self.assertEqual(parsed.footers, 0, "the footer is gone")
                next_links = [link for rel, link in parsed.links if rel == "next"]
                prev_links = [link for rel, link in parsed.links if rel == "prev"]
                up_links = [link for rel, link in parsed.links if rel == "up"]
                home_links = [link for rel, link in parsed.links if link == "/"]
                expected_next = [published[index + 1]] if index + 1 < len(published) else []
                expected_prev = [published[index - 1]] if index > 0 else []
                self.assertEqual(next_links, expected_next)
                self.assertEqual(prev_links, expected_prev)
                # الدرس الأول: السهم الخلفي رابط rel="up" إلى الرئيسة، فلا زر
                # ميت في أوله. وما بعده: لا rel="up"، والسهم الخلفي كما هو.
                self.assertEqual(up_links, ["/"] if index == 0 else [])
                # رابط الرئيسة في اللوحة في كل درس، وفي الأول معه سهمه.
                self.assertEqual(home_links, ["/", "/"] if index == 0 else ["/"])

    def test_published_arrows_match_the_current_published_order(self):
        """A page left un-rendered after a re-order keeps stale arrows."""
        published = publish_lesson.published_lesson_paths(REPO_ROOT)
        for index, href in enumerate(published):
            with self.subTest(href=href):
                parsed = self._parse(REPO_ROOT, href)
                next_links = [link for rel, link in parsed.links if rel == "next"]
                prev_links = [link for rel, link in parsed.links if rel == "prev"]
                expected_next = [published[index + 1]] if index + 1 < len(published) else []
                expected_prev = [published[index - 1]] if index > 0 else []
                self.assertEqual(next_links, expected_next, "stale next arrow")
                self.assertEqual(prev_links, expected_prev, "stale prev arrow")

    def test_arrows_follow_the_published_order(self):
        base = "/courses/programming-ai-baccalaureate-2/term-1/chapter-01/"
        first, third, fourth = (base + "lesson-%02d/" % n for n in (1, 3, 4))
        second = base + "lesson-02/"
        titles = {first: "الدرس الأول", second: "الدرس الثاني", third: "الدرس الثالث", fourth: "الدرس الرابع"}
        with tempfile.TemporaryDirectory() as root:
            for href in (first, third, fourth):
                self._write_page(root, href)
            self._write_hub(root, [(href, titles[href]) for href in (first, third, fourth)])
            strip = publish_lesson.build_lesson_strip(first, root)
            self.assertIn('rel="next" data-lesson-next href="%s"' % third, strip)
            self.assertNotIn('rel="prev"', strip)

            # A new lesson is published between the first and the third.
            self._write_page(root, second)
            self._write_hub(root, [(href, titles[href]) for href in (first, second, third, fourth)])
            self.assertIn('rel="next" data-lesson-next href="%s"' % second,
                          publish_lesson.build_lesson_strip(first, root))
            middle = publish_lesson.build_lesson_strip(second, root)
            self.assertIn('rel="prev" data-lesson-prev href="%s"' % first, middle)
            self.assertIn('rel="next" data-lesson-next href="%s"' % third, middle)
            # And the page that used to follow the first is now stale until re-rendered.
            committed = self._parse(root, first)
            self.assertEqual([link for rel, link in committed.links if rel == "next"], [])

    def test_rejects_invalid_duplicate_missing_and_out_of_order_destinations(self):
        base = "/courses/programming-ai-baccalaureate-2/term-1/chapter-01/"
        first = base + "lesson-01/"
        second = base + "lesson-02/"
        with tempfile.TemporaryDirectory() as root:
            for href in (first, second):
                self._write_page(root, href)
            cases = (
                ((first, first), "duplicate"),
                ((first, base + "lesson-03/"), "missing"),
                ((first.replace("/term-1/", "/term-2/"),), "invalid"),
                ((first.replace("/programming-ai-baccalaureate-2/", "/other/"),), "invalid"),
                ((second, first), "order"),
            )
            for links, error in cases:
                with self.subTest(links=links):
                    html = '<section id="lessons">%s</section>' % "".join(
                        '<a href="%s">lesson</a>' % href for href in links)
                    publish_lesson.write_with_ending(os.path.join(root, "index.html"), html, "crlf")
                    with self.assertRaisesRegex(ValueError, error):
                        publish_lesson.published_lesson_paths(root)


class AllNewLessonTests(unittest.TestCase):
    """ADR-0024 K1: `all` on a lesson with no canonical Manifest. With
    --in-place it creates the Manifest through `inventory` and continues; with
    --output-dir it stops with exit status 1 and writes nothing. Runs on a copy
    of lesson 1-1 in a temporary repository root; `verify` is replaced here
    because it scans the whole repository (tests/test_verify_lesson.py)."""

    LESSON = "lesson-01"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.config_path = os.path.join(CONFIG_DIR, self.LESSON + ".json")
        self.config = publish_lesson.load_config(self.config_path)
        c = self.config
        assets = os.path.join("assets", "lessons", c["course"], c["term"], c["chapter"], c["lesson"])
        shutil.copytree(os.path.join(REPO_ROOT, assets), os.path.join(self.root, assets))
        for name in ("index.html", "sitemap.xml"):
            shutil.copy2(os.path.join(REPO_ROOT, name), os.path.join(self.root, name))
        # The generated page carries the stylesheet's fingerprint, so the
        # fixture repository needs the stylesheet to reproduce it byte for byte.
        css_rel = os.path.join("assets", "css", "parmaga.css")
        os.makedirs(os.path.join(self.root, os.path.dirname(css_rel)), exist_ok=True)
        shutil.copy2(os.path.join(REPO_ROOT, css_rel), os.path.join(self.root, css_rel))
        for href in publish_lesson.published_lesson_paths(REPO_ROOT):
            rel = os.path.join(href[1:], "index.html")
            target = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(REPO_ROOT, rel), target)
        patcher = mock.patch.multiple(
            publish_lesson, REPO_ROOT=self.root, cmd_verify=lambda _config_path: 0)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.canonical = os.path.join(self.root, publish_lesson.manifest_relpath_for(c))

    def _run(self, output_dir=None, in_place=True):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = publish_lesson.cmd_all(self.config_path, output_dir, in_place=in_place)
        return rc, out.getvalue()

    def _bytes(self, root, relpath):
        with open(os.path.join(root, relpath), "rb") as f:
            return f.read()

    def test_in_place_creates_manifest_equal_to_committed(self):
        self.assertFalse(os.path.exists(self.canonical))
        self.assertEqual(self._run()[0], 0)
        c = self.config
        for rel in (publish_lesson.manifest_relpath_for(c),
                    publish_lesson.lesson_html_relpath_for(c),
                    publish_lesson.context_relpath_for(c),
                    "index.html", "sitemap.xml"):
            self.assertTrue(self._bytes(self.root, rel) == self._bytes(REPO_ROOT, rel), rel)

    def test_second_run_writes_nothing_in_repository(self):
        self.assertEqual(self._run()[0], 0)
        rc, out = self._run()
        self.assertEqual(rc, 0)
        inside = [line for line in out.splitlines()
                  if "wrote=" in line and (self.root + os.sep) in line]
        self.assertEqual(len(inside), 4, out)
        self.assertTrue(all(line.endswith("(wrote=False)") for line in inside), out)

    def test_output_dir_without_manifest_stops_and_writes_nothing(self):
        outdir = os.path.join(self.root, "out")
        os.mkdir(outdir)
        self.assertEqual(self._run(output_dir=outdir, in_place=False)[0], 1)
        self.assertFalse(os.path.exists(self.canonical))
        self.assertEqual(os.listdir(outdir), [])


if __name__ == "__main__":
    unittest.main()
