"""Tests for tools/publish_lesson.py: HTML escaping (ADR-0024 K2) and the
first regression net for the tool (ADR-0024 K3).

Standard library only, as required by ADR-0006 section 2. Nothing is written
inside the repository: files these tests write go to temporary directories
outside it, plus the tool's own publish_all_manifest.json in the system temp dir.
"""

from __future__ import annotations

import contextlib
import html.parser
import hashlib
import io
import json
import os
import pathlib
import re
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
        self._depth = 0
        self._inner_lines = []
        self.blocks = []
        self._capture = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img" and a.get("class") == "lesson-page-image":
            self.alts.append(a.get("alt"))
        elif tag == "meta" and (a.get("name") or a.get("property")):
            self.meta[a.get("name") or a.get("property")] = a.get("content")
        elif tag == "div" and a.get("class") == "transcript-body":
            # عدّاد عمق لا علم: الكتلة الخارجية عربية، وكل كتلة أعمق إنجليزية.
            # العلم الواحد كان يكفي ليومه، لكن العدّاد لا ينكسر لو زاد تداخل.
            self._depth += 1
            self._in_body = True
            if self._depth > 1:
                self._inner_lines = []
        elif tag in ("title", "h1"):
            self._capture = tag
            self._buf = []
        # عنوان الصفحة صار h3، وعنوان القسم h2 (ترقية العناوين)، والمتن بقي p؛
        # كلها سطور في نص الصفحة نفسه.
        elif tag in ("p", "h2", "h3") and self._in_body:
            self._capture = tag
            self._buf = []

    def handle_endtag(self, tag):
        if self._capture is not None and tag == self._capture:
            text = "".join(self._buf)
            if tag in ("p", "h2", "h3"):
                self.items.append(text)
                if self._depth > 1:
                    self._inner_lines.append(text)
            else:
                self.heads[tag] = text
            self._capture = None
        elif tag == "div" and self._depth:
            self._depth -= 1
            if self._depth == 0:
                self._in_body = False
            else:
                self.blocks.append(self._inner_lines)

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
        "pivotQuestionAr": title, "courseLabelAr": "\u0645\u0627\u062f\u0629\u060C \u062b\u0627\u0646\u064a\u0629 \u0628\u0643\u0627\u0644\u0648\u0631\u064a\u0627",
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
        self.assertIn('<h3 lang="en" dir="ltr">%s</h3>' % HOSTILE_ESCAPED,
                      self._block())

    def test_parser_recovers_original_text(self):
        parsed = _parse(self._block())
        self.assertEqual(parsed.alts, [HOSTILE])
        self.assertEqual(parsed.items, [HOSTILE])


class BuildHtmlEscapeTests(unittest.TestCase):
    """displayTitleAr and the meta description are escaped exactly once."""

    def setUp(self):
        # درس اصطناعي (9-9) لا رتبة وصف مسجّلة له في المنشئ: تُسجَّل هنا صراحةً،
        # لأن غيابها في مسار البناء خطأ مقصود لا يُسكَت عنه.
        self._saved = dict(publish_lesson.DESCRIPTION_TIERS)
        publish_lesson.DESCRIPTION_TIERS["9-9"] = 3

    def tearDown(self):
        publish_lesson.DESCRIPTION_TIERS.clear()
        publish_lesson.DESCRIPTION_TIERS.update(self._saved)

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
        self.assertEqual(
            parsed.heads["title"],
            "\u0634\u0631\u062d \u0627\u0644\u062f\u0631\u0633 9-9: %s | \u0628\u0631\u0645\u062c\u0629 \u062b\u0627\u0646\u064a\u0629 \u0628\u0643\u0627\u0644\u0648\u0631\u064a\u0627 %s"
            % (HOSTILE, publish_lesson.ACADEMIC_YEAR))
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
        """جولة النص كاملة، بترتيب المستند الجديد: عربي كل شريحة ثم إنجليزيها.

        كانت المقارنة على الترتيب المتشابك القديم (عربي، إنجليزي، عربي…).
        بعد عرض العربي مفتوحًا صار المستند يعرض عربي الشريحة ثم إنجليزيها في
        طيّ، فتُبنى القائمة المتوقعة بالترتيب نفسه. المقارنة لم تُخفَّف: كل
        سطر من الإعداد يُقارن حرفًا بحرف وبالترتيب داخل لغته.
        """
        config, _manifest, committed = self._load(lesson)
        parsed = _parse(committed.decode("utf-8"))
        self.assertEqual(parsed.alts, [p["descriptionAr"] for p in config["pages"]])
        expected = [i["text"] for p in config["pages"]
                    for lang in ("ar", "en")
                    for i in p["transcript"]
                    if (i["lang"] == "ar") == (lang == "ar")]
        self.assertEqual(parsed.items, expected)

    def test_lesson_01_page_regenerates_byte_for_byte(self):
        self._assert_regenerates("lesson-01")

    def test_lesson_02_page_regenerates_byte_for_byte(self):
        self._assert_regenerates("lesson-02")

    def test_lesson_01_transcript_round_trips(self):
        self._assert_round_trip("lesson-01")

    def test_lesson_02_transcript_round_trips(self):
        self._assert_round_trip("lesson-02")

    def _load_chapter_04(self, lesson, chapter="chapter-04"):
        """درس بعينه: CONFIG_DIR يشير إلى الوحدة الأولى وحدها."""
        base = os.path.join(os.path.dirname(CONFIG_DIR), chapter)
        config = publish_lesson.load_config(os.path.join(base, lesson + ".json"))
        path = os.path.join(REPO_ROOT, publish_lesson.lesson_html_relpath_for(config))
        with open(path, "rb") as f:
            return config, None, f.read()

    def _assert_visible_arabic_in(self, chapter, lesson):
        config, _manifest, committed = self._load_chapter_04(lesson, chapter)
        return self._assert_visible_arabic_body(config, committed)

    def _assert_visible_arabic(self, lesson):
        """العربي ظاهرًا في كتلة مفتوحة، والإنجليزي في طيّ متداخل باسمه.

        العقد هنا ليس أضعف من الجولة: كل لغة تُقارن بتسلسلها في الإعداد
        حرفًا بحرف وبالترتيب نفسه، والفرق الوحيد أن الكتلتين مفصولتان.
        """
        config, _manifest, committed = self._load_chapter_04(lesson)
        return self._assert_visible_arabic_body(config, committed)

    def _assert_visible_arabic_body(self, config, committed):
        html = committed.decode("utf-8")
        lesson = config["lesson"]
        parsed = _parse(html)
        # الترتيب المتوقّع: لكل صفحة عربيُها بترتيبه ثم إنجليزيُّها بترتيبه.
        expected = [i["text"] for p in config["pages"]
                    for lang in ("ar", "en")
                    for i in p["transcript"]
                    if (i["lang"] == "ar") == (lang == "ar")]
        self.assertEqual(parsed.items, expected,
                         "%s: نص الصفحات لا يطابق الإعداد باللغتين" % lesson)
        self.assertEqual(len(parsed.blocks), len(config["pages"]),
                         "%s: عدد الكتل الإنجليزية لا يساوي عدد الصفحات" % lesson)
        self.assertEqual(html.count('<details class="lesson-transcript" open>'),
                         len(config["pages"]), "%s: كتلة عربية غير مفتوحة" % lesson)
        self.assertEqual(html.count("<summary>النص الإنجليزي</summary>"),
                         len(config["pages"]), "%s: طيّ إنجليزي ناقص" % lesson)
        for block, page in zip(parsed.blocks, config["pages"]):
            expected = [i["text"] for i in page["transcript"] if i["lang"] != "ar"]
            self.assertEqual(block, expected, "%s %s: الكتلة الإنجليزية" % (lesson, page["id"]))

    def _visible_lessons(self):
        base = pathlib.Path(REPO_ROOT) / "tools" / "publish_configs" \
            / "programming-ai-baccalaureate-2" / "term-1"
        found = []
        for chapter in sorted(base.glob("chapter-0*")):
            for config_path in sorted(chapter.glob("lesson-*.json")):
                found.append((chapter.name, config_path.stem))
        return found

    def test_every_published_lesson_shows_arabic_and_folds_english(self):
        lessons = self._visible_lessons()
        self.assertEqual(len(lessons), 14)
        for chapter, lesson in lessons:
            with self.subTest(chapter=chapter, lesson=lesson):
                self._assert_visible_arabic_in(chapter, lesson)

    def test_a_slide_without_english_renders_no_empty_fold(self):
        """شريحة عربية بلا مقابل إنجليزي: لا صندوق «النص الإنجليزي» فارغًا."""
        config = publish_lesson.load_config(os.path.join(
            CONFIG_DIR, "lesson-01.json"))
        page = {"order": 2, "id": "page-002", "width": 1080, "height": 1350,
                "descriptionAr": "وصف"}
        arabic_only = [
            {"text": "عنوان عربي", "lang": "ar", "dir": "rtl"},
            {"text": "متن عربي", "lang": "ar", "dir": "rtl"},
        ]
        html = publish_lesson.render_page_block(page, arabic_only, 2, False, config)
        self.assertIn("عنوان عربي", html)
        self.assertNotIn("النص الإنجليزي", html,
                         "طيّ إنجليزي أُخرج لشريحة بلا نص إنجليزي")
        self.assertEqual(html.count('<details class="lesson-transcript"'), 1)

        with_english = arabic_only + [{"text": "English body", "lang": "en", "dir": "ltr"}]
        html = publish_lesson.render_page_block(page, with_english, 2, False, config)
        self.assertIn("النص الإنجليزي", html, "الطيّ الإنجليزي غاب مع وجود نص")
        self.assertEqual(html.count('<details class="lesson-transcript"'), 2)

    def test_every_published_lesson_is_in_the_visible_set(self):
        """المجموعة الظاهرة تغطي الدروس المنشورة كلها، فلا يبقى درس مطويًّا سهوًا."""
        keys = set(publish_lesson.VISIBLE_TRANSCRIPT_LESSONS)
        for chapter, lesson in self._visible_lessons():
            config = publish_lesson.load_config(os.path.join(
                os.path.dirname(CONFIG_DIR), chapter, lesson + ".json"))
            key = "%s/%s/%s/%s" % (config["course"], config["term"],
                                   config["chapter"], config["lesson"])
            self.assertIn(key, keys, "%s خارج المجموعة الظاهرة" % key)
        self.assertEqual(len(keys), 14)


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

    RECORDED = ["annotate_svg_title.py", "browser_baseline.py", "build_lesson_pdf.py",
                "build_sitemap.py",
                "check_schema.py", "fix_bidi_numbers.py", "indexnow.py",
                "lesson_schema.py", "normalize_rtl_svg.py", "publish_lesson.py",
                "verify_lesson.py"]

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
                # روابط الرئيسة: صفّ المسار أول اللوحة في كل درس، ورابط
                # «الرجوع إلى الصفحة الرئيسية» في تذييلها، وفي الأول سهم rel=up.
                self.assertEqual(home_links, ["/", "/", "/"] if index == 0 else ["/", "/"])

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
        # The page carries the install script's fingerprint too, so the fixture
        # repository needs the script for the same reason it needs the stylesheet.
        # الصفحات تشير إلى أغلفة الدروس كلها، فالنسخة الاختبارية تحتاج ملفات
        # SVG وحدها (لا الصوت) لتحسب البصمة نفسها.
        for svg in pathlib.Path(REPO_ROOT, "assets", "lessons").rglob("*.svg"):
            target = pathlib.Path(self.root, svg.relative_to(REPO_ROOT))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(svg, target)
        # وكل سكربت في الصفحة صار يحمل بصمة ملفه، فالمجلد كله لا سكربت التثبيت وحده.
        shutil.copytree(os.path.join(REPO_ROOT, "assets", "js"),
                        os.path.join(self.root, "assets", "js"))
        # وبصمة البناء تشمل مقاسات صورة الإعلان المحمّلة مسبقًا، فنسخة الاختبار
        # تحتاجها لتحسب البصمة نفسها؛ بلاها تخرج بصمة أخرى فيفشل الاختبار على
        # منشئ سليم — وهو ما كشفته هذه الصورة حين دخلت البصمة.
        for url in publish_lesson.SW_AD_IMAGES:
            rel = url.lstrip("/")
            target = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(REPO_ROOT, rel), target)
        for href in publish_lesson.published_lesson_paths(REPO_ROOT):
            rel = os.path.join(href[1:], "index.html")
            target = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(REPO_ROOT, rel), target)
        # صفحات المنهج الست جزء من المستودع، فنسخة الاختبار تعكسها: بلاها يخرج
        # صف التنقل في النسخة ناقصًا فيفشل الاختبار على المنشئ السليم.
        for hub_path, _html in publish_lesson.build_hub_pages():
            rel = os.path.join(hub_path[1:], "index.html")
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


class TermTwoUnitButtonTests(unittest.TestCase):
    """قاعدة صفحة الترم تُطبَّق على الترم الثاني يوم تُنشر دروسه، لا بعده."""

    def test_a_published_term_two_unit_reads_as_the_term_button(self):
        from unittest import mock
        with mock.patch.object(publish_lesson, "_hub_lessons",
                               return_value={"chapter-05": [{"code": "5-1"}]}), \
                mock.patch.object(publish_lesson, "_unit_block", return_value=""):
            pages = dict(publish_lesson.build_hub_pages())
        html = pages[publish_lesson.TERM2_PATH]
        self.assertIn('class="hub-nav-primary" href="%schapter-05/"'
                      % publish_lesson.TERM2_PATH, html)

    def test_an_unpublished_term_two_unit_stays_text(self):
        pages = dict(publish_lesson.build_hub_pages())
        html = pages[publish_lesson.TERM2_PATH]
        self.assertIn('<h2 id="chapter-05" class="home-unit-title">', html)
        self.assertNotIn('href="%schapter-05/"' % publish_lesson.TERM2_PATH, html)

class LessonPdfTests(unittest.TestCase):
    """لكل درس ملف PDF حقيقي، وصفحته تربطه، والزر لا يُطبع."""

    def test_every_lesson_links_an_existing_pdf(self):
        root = pathlib.Path(REPO_ROOT, "tools", "publish_configs", "programming-ai-baccalaureate-2",
                            "term-1")
        for config_path in sorted(root.glob("chapter-*/lesson-*.json")):
            config = publish_lesson.load_config(str(config_path))
            chapter, lesson = config["chapter"], config["lesson"]
            page = os.path.join(REPO_ROOT, "courses", "programming-ai-baccalaureate-2",
                                "term-1", chapter, lesson, "index.html")
            with open(page, encoding="utf-8") as f:
                html = f.read()
            href = "/assets/pdf/%s-%s.pdf" % (chapter, lesson)
            self.assertIn('href="%s" download' % href, html, lesson)
            pdf = os.path.join(REPO_ROOT, href.lstrip("/"))
            self.assertTrue(os.path.isfile(pdf), pdf)
            self.assertGreater(os.path.getsize(pdf), 100000, pdf)

    def test_the_download_link_is_red_text_inside_the_lede(self):
        with open(os.path.join(REPO_ROOT, "assets", "css", "parmaga.css"),
                  encoding="utf-8") as f:
            css = f.read()
        # في الطباعة وفي الملف: نصٌّ عادي داخل الجملة، بلا لون ولا خط.
        self.assertIn("color: inherit;\n  text-decoration: none;", css)
        # على الشاشة وحدها: أحمر، وهو الرابط.
        self.assertIn("@media screen {", css)
        self.assertIn("color: var(--pg-red-600);", css)

if __name__ == "__main__":
    unittest.main()
class SeoTitlesTests(unittest.TestCase):
    """عناوين الدروس وأوصافها: سلاسل ذهبية من المواصفة النهائية.

    السنة من `publish_lesson.ACADEMIC_YEAR` وحدها، والرتبة من الخريطة المسجّلة،
    فالسلسلة الكاملة هنا هي العقد: تغيّرها بغير قرار يفشل هنا.
    """

    TITLES = {
        "1-1": "شرح الدرس 1-1: تطور تكنولوجيا المعلومات والتحول الاجتماعي | برمجة تانية بكالوريا 2027",
        "1-2": "شرح الدرس 1-2: كيف يعمل الذكاء الاصطناعي | برمجة تانية بكالوريا 2027",
        "1-3": "شرح الدرس 1-3: الذكاء الاصطناعي في الحياة اليومية والصناعة | برمجة تانية بكالوريا 2027",
        "1-4": "شرح الدرس 1-4: القضايا الأخلاقية المتعلقة بالذكاء الاصطناعي | برمجة تانية بكالوريا 2027",
        "2-1": "شرح الدرس 2-1: تقنيات التشفير والمصادقة | برمجة تانية بكالوريا 2027",
        "2-2": "شرح الدرس 2-2: تصميم أمان الشبكات | برمجة تانية بكالوريا 2027",
        "2-3": "شرح الدرس 2-3: الاستجابة للحوادث وإدارة المخاطر | برمجة تانية بكالوريا 2027",
        "3-1": "شرح الدرس 3-1: البنية العامة لتطبيقات الويب | برمجة تانية بكالوريا 2027",
        "3-2": "شرح الدرس 3-2: طرق اتصال تطبيقات الويب | برمجة تانية بكالوريا 2027",
        "3-3": "شرح الدرس 3-3: أساسيات تكنولوجيا الواجهة الأمامية | برمجة تانية بكالوريا 2027",
        "4-1": "شرح الدرس 4-1: أنواع الوسائط وخصائصها | برمجة تانية بكالوريا 2027",
        "4-2": "شرح الدرس 4-2: تصميم المعلومات وتجربة المستخدم للمواقع الإلكترونية | برمجة تانية بكالوريا 2027",
        "4-3": "شرح الدرس 4-3: أساليب تقييم المواقع الإلكترونية | برمجة تانية بكالوريا 2027",
        "4-4": "شرح الدرس 4-4: عملية التحسين التكراري للمواقع الإلكترونية | برمجة تانية بكالوريا 2027",
    }

    DESCRIPTIONS = {
        "1-1": "شرح تطور تكنولوجيا المعلومات والتحول الاجتماعي لتانية ثانوي بكالوريا: مراحل تطور الحاسب وقانون مور والحوسبة السحابية، والأثر الاجتماعي لكل مرحلة.",
        "1-2": "شرح كيف يعمل الذكاء الاصطناعي لتانية ثانوي بكالوريا: الفرق بين التعلّم الآلي والتعلّم العميق والذكاء الاصطناعي التوليدي، وأين يقع كل واحد منهم.",
        "1-3": "شرح الذكاء الاصطناعي في الحياة اليومية والصناعة لتانية ثانوي بكالوريا: أين يبرع، وأين يحتاج الحذر، وأمثلة من الرعاية الصحية والزراعة والصناعة.",
        "1-4": "شرح القضايا الأخلاقية المتعلقة بالذكاء الاصطناعي لتانية ثانوي بكالوريا: التحيز والخصوصية والمساءلة والشفافية والعدالة، وأمثلة على كل قضية.",
        "2-1": "شرح تقنيات التشفير والمصادقة لتانية ثانوي بكالوريا: كيف يعمل التشفير وTLS وHTTPS، والمصادقة الثنائية، وكيف يحميان الاتصال والخدمات.",
        "2-2": "شرح تصميم أمان الشبكات لتانية ثانوي بكالوريا: جدار الحماية وVPN والمنطقة المعزولة DMZ، ولماذا يظل النظام محميًا لو سقط دفاع واحد.",
        "2-3": "شرح الاستجابة للحوادث وإدارة المخاطر لتانية ثانوي بكالوريا: المراحل الست من التحضير للاستعادة، والفرق بين الاحتواء والاستئصال، وترتيب المخاطر.",
        "3-1": "شرح البنية العامة لتطبيقات الويب لتانية ثانوي بكالوريا: الواجهة الأمامية والخلفية وقاعدة البيانات، ورحلة الطلب من النقرة حتى الاستجابة.",
        "3-2": "شرح طرق اتصال تطبيقات الويب لتانية ثانوي بكالوريا: العميل والخادم، والطلب والاستجابة، وHTTP وHTTPS، وأين تكمن الحماية.",
        "3-3": "شرح أساسيات تكنولوجيا الواجهة الأمامية لتانية ثانوي بكالوريا: كيف تعمل HTML وCSS وJavaScript معًا، وHTML الدلالية وإمكانية الوصول.",
        "4-1": "شرح أنواع الوسائط وخصائصها لتانية ثانوي بكالوريا: التلفزيون والراديو والصحيفة والموقع ووسائل التواصل، والدفع والسحب، وكيف تختار الوسيلة.",
        "4-2": "شرح تصميم المعلومات وتجربة المستخدم للمواقع الإلكترونية لتانية ثانوي بكالوريا: كيف يُخطَّط الموقع حول مستخدميه، وما يجعل الصفحة واضحة وسهلة الاستخدام.",
        "4-3": "شرح أساليب تقييم المواقع الإلكترونية لتانية ثانوي بكالوريا: التقييم النوعي والكمي، ولوحة التحليلات، ولماذا الجمع بين الأرقام وآراء المستخدمين.",
        "4-4": "شرح عملية التحسين التكراري للمواقع الإلكترونية لتانية ثانوي بكالوريا: الملاحظات وبيانات الاستخدام واختبار A/B، والهدف القابل للقياس الذي يحكم على التحسين.",
    }

    def _configs(self):
        out = {}
        root = os.path.join(REPO_ROOT, "tools", "publish_configs")
        for folder, _dirs, names in os.walk(root):
            for name in sorted(names):
                if not name.endswith(".json"):
                    continue
                config = publish_lesson.load_config(os.path.join(folder, name))
                out[config["displayNumber"]] = config
        return out

    def _grade(self, config):
        return config["courseLabelAr"].split("\u060C")[-1].strip()

    def _homepage(self):
        with open(os.path.join(REPO_ROOT, "index.html"), encoding="utf-8") as handle:
            return handle.read()

    def test_every_lesson_title_matches_the_agreed_string(self):
        configs = self._configs()
        self.assertEqual(sorted(configs), sorted(self.TITLES))
        for code, config in configs.items():
            with self.subTest(code=code):
                title = publish_lesson.lesson_page_title(config, self._grade(config))
                self.assertEqual(title, self.TITLES[code])
                # السقف يحرس ضد عنوان بلا حدّ، لا ضد عنوان يفرضه رسم الدرس.
                # 4-2 صار 94 لأن الرسم يقول «للمواقع الإلكترونية»، فالسقف رُفع
                # إلى 95 بقرار المالك: الكلمات تتبع الرسم، والرقم لنا يتحرّك.
                # فإن تجاوز درسٌ 95 لاحقًا، يُنظر في اللاحقة لا في اسم الدرس.
                self.assertLessEqual(len(title), 95)
                self.assertNotIn("Parmaga", title)

    def test_every_lesson_description_matches_the_agreed_string(self):
        for code, config in self._configs().items():
            with self.subTest(code=code):
                desc = publish_lesson.lesson_meta_description(config, self._grade(config))
                self.assertEqual(desc, self.DESCRIPTIONS[code])
                self.assertLessEqual(len(desc), publish_lesson.META_DESCRIPTION_MAX)
                # النص المعتمد يبدأ بـ«شرح»، لا بسؤال الدرس: الوصف صار بيانات
                # معتمدة لا اشتقاقًا من السؤال.
                self.assertTrue(desc.startswith("شرح "))

    def test_recorded_tiers_cover_every_published_lesson(self):
        self.assertEqual(sorted(publish_lesson.DESCRIPTION_TIERS), sorted(self._configs()))

    def test_a_lesson_without_a_recorded_tier_takes_the_first_that_fits(self):
        # العقد تغيّر بقرار: الجدول اليدوي كان يتأخر عن كل درس جديد فيوقف النشر
        # لأجل رتبة وصف. صار الدرس الجديد يأخذ أول رتبة يتّسع لها الوصف، وتبقى
        # الحماية الحقيقية: لا وصف يتجاوز السقف، وإن لم تتّسع رتبة يتوقف البناء.
        config = publish_lesson.load_config(os.path.join(CONFIG_DIR, "lesson-01.json"))
        config.pop("metaDescriptionAr", None)   # درس جديد بلا وصف معتمد بعد
        desc = publish_lesson.lesson_meta_description(dict(config, displayNumber="9-9"), "x")
        self.assertLessEqual(len(desc), publish_lesson.META_DESCRIPTION_MAX)
        self.assertTrue(desc.startswith(config["pivotQuestionAr"]))

    def test_a_lesson_whose_description_fits_no_tier_fails_the_build(self):
        config = publish_lesson.load_config(os.path.join(CONFIG_DIR, "lesson-01.json"))
        config.pop("metaDescriptionAr", None)
        long_pivot = "س" * (publish_lesson.META_DESCRIPTION_MAX + 10)
        with self.assertRaises(SystemExit):
            publish_lesson.lesson_meta_description(
                dict(config, displayNumber="9-9", pivotQuestionAr=long_pivot), "x")

    def test_academic_year_boundary_is_september_first(self):
        import datetime
        for day, expected in (((2026, 8, 31), "2026"), ((2026, 9, 1), "2027"),
                              ((2027, 8, 31), "2027"), ((2027, 9, 1), "2028")):
            with self.subTest(day=day):
                self.assertEqual(
                    publish_lesson.academic_year_for(datetime.date(*day)), expected)

    def test_a_stale_year_fails_the_build(self):
        import datetime
        publish_lesson.assert_academic_year(datetime.date(2026, 12, 22))
        with self.assertRaises(SystemExit):
            publish_lesson.assert_academic_year(datetime.date(2027, 9, 1))

    def test_the_homepage_title_is_sixty_five_characters_and_matches_og(self):
        import re as _re
        html = self._homepage()
        titles = _re.findall(r"<title>([^<]*)</title>", html)
        self.assertEqual(len(titles), 1)
        self.assertEqual(
            titles[0],
            "\u0645. \u0639\u0645\u0631\u0648 \u0639\u0628\u062f\u0627\u0644\u0633\u0644\u0627\u0645 \u2014 \u0627\u0644\u0628\u0631\u0645\u062c\u0629 \u0648\u0627\u0644\u0630\u0643\u0627\u0621 \u0627\u0644\u0627\u0635\u0637\u0646\u0627\u0639\u064a \u062b\u0627\u0646\u064a\u0629 \u0628\u0643\u0627\u0644\u0648\u0631\u064a\u0627 2027")
        self.assertEqual(len(titles[0]), 65)
        self.assertIn('property="og:title" content="' + titles[0] + '"', html)
        self.assertIn(publish_lesson.ACADEMIC_YEAR, titles[0])

    def test_the_homepage_description_matches_its_og_description(self):
        import re as _re
        html = self._homepage()
        desc = _re.findall(r'<meta name="description" content="([^"]*)"', html)
        self.assertEqual(len(desc), 1)
        self.assertIn('property="og:description" content="' + desc[0] + '"', html)
        self.assertLessEqual(len(desc[0]), publish_lesson.META_DESCRIPTION_MAX)

    def test_the_lede_carries_the_pivot_question_and_a_conditional_audio_clause(self):
        config = publish_lesson.load_config(os.path.join(CONFIG_DIR, "lesson-01.json"))
        subject = "\u0627\u0644\u062f\u0631\u0633 \u0627\u0644\u0623\u0648\u0644 \u0645\u0646 \u0627\u0644\u0648\u062d\u062f\u0629 \u0627\u0644\u0623\u0648\u0644\u0649"
        with_audio = publish_lesson.build_lesson_lede(config, subject, True)
        without = publish_lesson.build_lesson_lede(config, subject, False)
        for text in (with_audio, without):
            self.assertIn(config["pivotQuestionAr"], text)
        self.assertIn("\u0645\u0639 \u062a\u0633\u062c\u064a\u0644 \u0635\u0648\u062a\u064a", with_audio)
        self.assertNotIn("\u0645\u0639 \u062a\u0633\u062c\u064a\u0644 \u0635\u0648\u062a\u064a", without)

def _walk_nodes(value):
    """كل العقد في كتلة JSON-LD، بأي عمق."""
    if isinstance(value, dict):
        yield value
        for item in value.values():
            for node in _walk_nodes(item):
                yield node
    elif isinstance(value, list):
        for item in value:
            for node in _walk_nodes(item):
                yield node


class StructuredDataTests(unittest.TestCase):
    """JSON-LD: كتلة @graph واحدة على كل صفحة من 23، تُحلَّل وتُطابق مصدرها.

    الكتل مصدرها `tools/schema_blocks.json`، و`dateModified` يُحسب عند النشر من
    تاريخ محتوى الصفحة لا من تاريخ التشغيل، فالمقارنة هنا مع ناتج
    `publish_lesson.schema_for_path` لا مع الملف الخام.

    وتغيّر العقد مرات بقرار: أُضيف فتات المسار إلى الدروس بعد أن كان ممنوعًا،
    ثم أُعيد الشكل بعد مراجعتين: لا `offers` ولا `hasCourseInstance` (نتيجة
    «معلومات المقرر» أُزيلت من جوجل في سبتمبر 2025)، ولا `hasPart` ولا
    `isAccessibleForFree` على المقرر (كانا يُنتجان «Paywalled Content»)،
    والمنهج سبع وحدات في `syllabusSections`، والدرس `LearningResource` وحده
    معًا، ورقمه في `isPartOf` إلى وحدته ومقرره.
    """

    COURSE_URL = "/courses/programming-ai-baccalaureate-2/"
    COURSE_ID = "https://parmaga.com/courses/programming-ai-baccalaureate-2/#course"
    SITE = "https://parmaga.com"
    DEAD = ("offers", "hasCourseInstance", "courseMode", "hasPart", "aggregateRating",
            "review")

    def _pages(self):
        root = pathlib.Path(REPO_ROOT)
        pages = {"/": root / "index.html", "/terms/": root / "terms" / "index.html"}
        for path in sorted(root.glob("courses/**/index.html")):
            url = "/" + str(path.relative_to(root)).replace("\\", "/")[:-len("index.html")]
            pages[url] = path
        return pages

    def _blocks(self, path):
        text = path.read_text(encoding="utf-8")
        return re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, flags=re.S)

    def _graph(self, path):
        raw = self._blocks(path)
        self.assertEqual(len(raw), 1)
        block = json.loads(raw[0].replace("<\\/", "</"))
        self.assertEqual(block["@context"], "https://schema.org")
        self.assertNotIn("@context", json.dumps(block["@graph"]))
        return block["@graph"]

    def _by_type(self, graph, wanted):
        out = []
        for node in graph:
            kind = node["@type"]
            if (wanted in kind) if isinstance(kind, list) else (kind == wanted):
                out.append(node)
        return out

    def test_every_page_matches_the_published_blocks(self):
        pages = self._pages()
        expected = publish_lesson.schema_blocks()
        self.assertEqual(sorted(pages), sorted(expected))
        total = 0
        for url, path in pages.items():
            with self.subTest(url=url):
                published = re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                                       publish_lesson.schema_for_path(url), flags=re.S)
                parsed = [json.loads(item.replace("<\\/", "</")) for item in self._blocks(path)]
                self.assertEqual(parsed, [json.loads(item.replace("<\\/", "</")) for item in published])
                total += len(parsed)
        self.assertEqual(total, 23)

    def test_every_page_has_one_website_one_org_one_instructor_and_a_webpage(self):
        for url, path in self._pages().items():
            with self.subTest(url=url):
                graph = self._graph(path)
                self.assertEqual(len(self._by_type(graph, "WebSite")), 1)
                self.assertEqual(self._by_type(graph, "WebSite")[0]["name"], "Parmaga")
                self.assertEqual(len(self._by_type(graph, "EducationalOrganization")), 1)
                self.assertEqual(len(self._by_type(graph, "Person")), 1)
                pages = [n for n in graph if n["@type"] in ("WebPage", "CollectionPage")]
                self.assertEqual(len(pages), 1)
                page = pages[0]
                self.assertEqual(page["@id"], self.SITE + url + "#webpage")
                self.assertEqual(page["url"], self.SITE + url)
                # صفحة الدرس تحمل اللغتين فتقولهما؛ وغيرها عربية وحدها.
                expected_lang = (["ar", "en"] if "/lesson-" in url else "ar")
                self.assertEqual(page["inLanguage"], expected_lang)
                self.assertEqual(page["isPartOf"], {"@id": self.SITE + "/#website"})
                self.assertRegex(page["dateModified"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
                self.assertRegex(page["datePublished"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
                self.assertLessEqual(page["datePublished"], page["dateModified"])

    def test_profiles_belong_to_the_node_the_owner_named(self):
        """القناة على المؤسسة وعلى صاحبها، وفيسبوك على صاحبها وحده.

        المالك كتب «youtube.com/@parmagaa دا لينك قناتى الرسمية»، فكلمته تحسم
        الهوية ولو بدا الاسم شخصيًّا، فالقناة تُذكر على الاثنين: المؤسسة التي
        تنشر، والمدرّس الذي يظهر فيها. أما فيسبوك فقد أُخرج بقرار: لا يُثبَّت
        رابطٌ لم يُقرأ بنفسه، فلم يُقرأ آليًّا، ثم أكّده المالك بنفسه فعاد. و`youtube.com/@parmaga`
        قناة أخرى، فيديو واحد عمره 17 سنة، ليست له، فلا تُضاف.
        """
        for url, path in self._pages().items():
            with self.subTest(url=url):
                graph = self._graph(path)
                org = self._by_type(graph, "EducationalOrganization")[0]
                person = self._by_type(graph, "Person")[0]
                channel = "https://www.youtube.com/@parmagaa"
                self.assertEqual(org["sameAs"], [channel])
                # فيسبوك على الشخص لا على المؤسسة، بقول المالك إنها صفحته.
                self.assertEqual(person["sameAs"],
                                 ["https://www.facebook.com/parmaga", channel])
                # صاحب المؤسسة يُشار إليه من المؤسسة، ورابط الشخص لم يعد
                # يشير إلى صفحة المدرسة.
                self.assertEqual(org["founder"], {"@id": self.SITE + "/#instructor"})
                self.assertNotIn("url", person)
                # صورة للمؤسسة إلى جانب الشعار، ولا عنوان مقدَّر لها.
                self.assertTrue(org["image"].startswith(self.SITE + "/assets/images/"))
                self.assertNotIn("address", org)
                self.assertEqual(org["logo"]["url"], self.SITE + "/assets/images/fav192.png")
                for node in graph:
                    for profile in node.get("sameAs", []):
                        self.assertFalse(profile.rstrip("/").endswith("@parmaga"))
                if url == "/":
                    self.assertEqual(org["telephone"], "+201556450850")
                else:
                    self.assertNotIn("telephone", org)

    def test_every_breadcrumb_matches_the_visible_trail(self):
        """الفتات يقول ما يراه الزائر: نفس الأسماء، ونفس العدد، والأخير بلا رابط.

        وُجد الخلل فعلًا: صفحات الوحدات كانت تكتب «الوحدة الأولى: تكنولوجيا
        المعلومات والمجتمع» في البيانات وتعرض «الوحدة الأولى» على الشاشة.
        """
        import html as html_mod
        checked = 0
        for url, path in self._pages().items():
            body = path.read_text(encoding="utf-8")
            trail = re.search(r'<nav class="hub-crumb"[^>]*>(.*?)</nav>', body, re.S)
            if not trail:
                continue
            with self.subTest(url=url):
                cells = re.findall(r"<li>(.*?)</li>", trail.group(1), re.S)
                visible = [html_mod.unescape(re.sub(
                    r"<[^>]+>", "",
                    re.sub(r'<span class="crumb-sep".*?</span>', "", cell))).strip()
                    for cell in cells]
                crumbs = self._by_type(self._graph(path), "BreadcrumbList")
                self.assertEqual(len(crumbs), 1)
                items = crumbs[0]["itemListElement"]
                self.assertEqual([i["name"] for i in items], visible)
                self.assertEqual([i["position"] for i in items],
                                 list(range(1, len(visible) + 1)))
                self.assertEqual(items[0]["item"], self.SITE + "/")
                self.assertNotIn("item", items[-1])
                checked += 1
        self.assertGreaterEqual(checked, 22)

    def test_no_dead_course_info_properties_anywhere(self):
        """خصائص CourseInfo الميتة تُمنع على عقدة Course وحدها.

        الحارس كان يمنعها في أي موضع من الكتلة، وهو أوسع من سببه: القائمة
        كلها خصائص وُضعت لـCourseInfo ثم أعلنت Google إهمالها، ومنها hasPart.
        وhasPart كانت صالحة على LearningResource وتحمل أقسام الدرس، ثم أُخرجت
        منه بقرار (ADR-0032 ملحق 6) لأنها كانت تكرر عناوين teaches نفسها
        WebPageElement باسم ورابط مرساة. فالنطاق هنا هو العقدة التي تُهمّ:
        Course. وما زاد على ذلك ممنوع كما كان، ومنه hasPart في أي عقدة.
        """
        for url, blocks in publish_lesson.schema_blocks().items():
            with self.subTest(url=url):
                for node in _walk_nodes(blocks):
                    if node.get("@type") != "Course":
                        continue
                    for field in self.DEAD:
                        self.assertNotIn(field, node,
                                         "%s: Course carries dead %s" % (url, field))

    def test_lesson_pages_carry_breadcrumb_article_and_both_parents(self):
        for url, path in self._pages().items():
            if "/lesson-" not in url:
                continue
            with self.subTest(url=url):
                graph = self._graph(path)
                # الفتات يوصف المسار الكامل كما يُعرض في لوحة الدروس:
                # الرئيسية › المنهج › الترم › الوحدة › الدرس، وبلا item للأخير.
                crumbs = self._by_type(graph, "BreadcrumbList")
                self.assertEqual(len(crumbs), 1)
                items = crumbs[0]["itemListElement"]
                self.assertEqual([i["position"] for i in items], [1, 2, 3, 4, 5])
                self.assertEqual([i["name"] for i in items][:2], ["الرئيسية", "المنهج"])
                self.assertEqual(items[0]["name"], "الرئيسية")
                self.assertEqual(items[0]["item"], self.SITE + "/")
                self.assertNotIn("item", items[-1])
                # المستويات الأربعة الأولى روابط، والخامس هو الصفحة نفسها.
                for item in items[:-1]:
                    self.assertTrue(item["item"].startswith(self.SITE + "/"))
                # والاسم الأخير هو ما تقوله اللوحة عن موضعك فيها.
                panel = re.search(r'<nav class="hub-crumb"[^>]*>.*?'
                                  r'aria-current="page">([^<]*)<',
                                  path.read_text(encoding="utf-8"), re.S).group(1).strip()
                self.assertEqual(items[-1]["name"], panel)
                resource = self._by_type(graph, "LearningResource")
                self.assertEqual(len(resource), 1)
                resource = resource[0]
                # ليس خبرًا: النوع LearningResource وحده بقرار المالك.
                self.assertEqual(resource["@type"], "LearningResource")
                unit = url.rsplit("/lesson-", 1)[0] + "/"
                # الوحدة تُعرَّف في السطر نفسه بمعرّفها واسمها ورابطها، فلا إحالة
                # معلّقة إلى عقدة لا وجود لها في هذه الصفحة.
                # الوحدة صارت عقدة Syllabus معرَّفة في الصفحة نفسها، والدرس
                # يحيل إليها بـ@id كما يحيل إلى المقرر.
                self.assertEqual(resource["isPartOf"], [{"@id": self.SITE + unit + "#unit"},
                                                        {"@id": self.COURSE_ID}])
                syllabus = self._by_type(graph, "Syllabus")
                self.assertEqual(len(syllabus), 1)
                self.assertEqual(syllabus[0]["@id"], self.SITE + unit + "#unit")
                self.assertEqual(syllabus[0]["url"], self.SITE + unit)
                self.assertTrue(syllabus[0]["name"])
                self.assertEqual(resource["inLanguage"], ["ar", "en"])
                self.assertEqual(resource["accessMode"], ["textual", "visual", "auditory"])
                self.assertNotIn("isAccessibleForFree", resource)
                # العنوان في headline عربيًّا، والإنجليزي في alternateName وحده.
                self.assertEqual(resource["headline"], resource["name"])
                manifest = os.path.join(REPO_ROOT, "docs/content/manifests",
                                        "programming-ai-baccalaureate-2/term-1",
                                        url.split("/term-1/")[1].rstrip("/") + ".json")
                self.assertEqual(resource["alternateName"],
                                 json.load(open(manifest, encoding="utf-8"))["displayTitleEn"])
                self.assertEqual(resource["provider"], {"@id": self.SITE + "/#org"})
                self.assertEqual(resource["author"], {"@id": self.SITE + "/#instructor"})
                # teaches صارت عناوين الأقسام نفسها بدل جملة واحدة: كل عنوان
                # منها موجود حرفيًّا في نص الصفحة، فلا يُدّعى ما لا يُقرأ.
                self.assertIsInstance(resource["teaches"], list)
                self.assertGreaterEqual(len(resource["teaches"]), 10)
                body = path.read_text(encoding="utf-8")
                for title in resource["teaches"]:
                    self.assertIn(html.escape(title, quote=True) if False else title,
                                  html.unescape(body), title)
                # التواريخ على الصفحة لا على المورد، فلا تتكرر في عقدتين.
                self.assertNotIn("datePublished", resource)
                self.assertNotIn("dateModified", resource)
                course = self._by_type(graph, "Course")
                self.assertEqual(len(course), 1)
                self.assertEqual(course[0]["@id"], self.COURSE_ID)
                for field in ("name", "description", "url", "provider"):
                    self.assertIn(field, course[0])
                page = [n for n in graph if n["@type"] in ("WebPage", "CollectionPage")][0]
                self.assertEqual(page["mainEntity"], {"@id": resource["@id"]})

    def test_the_course_page_defines_the_entity_lessons_point_at(self):
        graph = self._graph(self._pages()[self.COURSE_URL])
        course = self._by_type(graph, "Course")
        self.assertEqual(len(course), 1)
        course = course[0]
        self.assertEqual(course["@id"], self.COURSE_ID)
        for field in ("name", "description", "url", "inLanguage", "educationalLevel",
                      "provider", "author", "syllabusSections"):
            with self.subTest(field=field):
                self.assertIn(field, course)
        # instructor ليست خاصية في Course: قائمة schema.org/Course لا تحتويها،
        # ومُحقِّق schema.org يعدّها UNKNOWN_FIELD. وكانت تشير إلى @id نفسه الذي
        # يشير إليه author، فلا معلومة تُفقد بإزالتها. العقد الآن هو العكس:
        # وجودها فشل.
        self.assertNotIn("instructor", course)
        self.assertNotIn("isAccessibleForFree", course)
        sections = course["syllabusSections"]
        self.assertEqual(len(sections), 7)
        self.assertEqual([s["@type"] for s in sections], ["Syllabus"] * 7)
        published = [s for s in sections if "url" in s]
        self.assertEqual(len(published), 4)
        for section in published:
            self.assertTrue(section["url"].startswith(self.SITE + self.COURSE_URL))
        crumbs = self._by_type(graph, "BreadcrumbList")[0]["itemListElement"]
        self.assertEqual([c["name"] for c in crumbs], ["الرئيسية", "المنهج"])
        page = [n for n in graph if n["@type"] in ("WebPage", "CollectionPage")][0]
        self.assertEqual(page["mainEntity"], {"@id": self.COURSE_ID})

    def test_each_unit_declares_its_lessons_in_order(self):
        root = pathlib.Path(REPO_ROOT)
        for path in sorted(root.glob("courses/**/chapter-*/index.html")):
            url = "/" + str(path.relative_to(root)).replace("\\", "/")[:-len("index.html")]
            with self.subTest(url=url):
                page = [n for n in self._graph(path) if n["@type"] == "CollectionPage"][0]
                listing = page["mainEntity"]
                self.assertEqual(listing["@type"], "ItemList")
                items = listing["itemListElement"]
                self.assertEqual(listing["numberOfItems"], len(items))
                self.assertEqual([i["position"] for i in items], list(range(1, len(items) + 1)))
                for item in items:
                    self.assertTrue(item["url"].startswith(self.SITE + url))
                    self.assertTrue(item["name"])

    def test_the_terms_page_carries_the_trail_it_shows(self):
        """صفحة الشروط تعرض «الرئيسية ‹ حقوق النشر وشروط الاستخدام»، فتحمله وسمًا."""
        graph = self._graph(self._pages()["/terms/"])
        crumbs = self._by_type(graph, "BreadcrumbList")
        self.assertEqual(len(crumbs), 1)
        items = crumbs[0]["itemListElement"]
        self.assertEqual([(c["position"], c["name"]) for c in items],
                         [(1, "الرئيسية"), (2, "حقوق النشر وشروط الاستخدام")])
        self.assertEqual(items[0]["item"], self.SITE + "/")
        self.assertNotIn("item", items[1])
        page = [n for n in graph if n["@type"] in ("WebPage", "CollectionPage")][0]
        self.assertEqual(page["breadcrumb"], {"@id": self.SITE + "/terms/#breadcrumb"})

    def test_the_schema_check_tool_finds_nothing(self):
        sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
        import check_schema
        problems, pages = check_schema.check(REPO_ROOT)
        self.assertEqual(pages, 23)
        self.assertEqual(problems, [])

    def test_every_id_reference_resolves_inside_its_own_page(self):
        """لا إحالة معلّقة: المقرر معرَّف في صفحة الدرس كما في صفحته."""
        for url, path in self._pages().items():
            with self.subTest(url=url):
                graph = self._graph(path)
                defined = {n.get("@id") for n in graph if n.get("@id")}
                referenced = set()

                def walk(node):
                    if isinstance(node, dict):
                        if set(node) == {"@id"}:
                            referenced.add(node["@id"])
                        for value in node.values():
                            walk(value)
                    elif isinstance(node, list):
                        for value in node:
                            walk(value)

                walk(graph)
                self.assertEqual(referenced - defined, set())


class CacheBusterTests(unittest.TestCase):
    """كل صفحة مخدومة تربط الورقة ببصمة تساوي بصمة الملف الآن.

    الاختبار يمشي على الصفحات المولّدة نفسها لا على قائمة يحتفظ بها إنسان:
    القائمة هي الطريقة التي نسي بها رابطان البصمة اليوم.
    """

    def test_every_lesson_image_is_versioned_with_its_own_file_hash(self):
        """كل مرجع SVG يحمل بصمة ملفه، وعدد البصمات يساوي عدد المراجع."""
        root = pathlib.Path(REPO_ROOT)
        for path in sorted(root.glob("**/index.html")):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            refs = re.findall(
                r'(?:src|href)="(/assets/lessons/[^"?#]+\.svg)(?:\?v=([0-9a-f]+))?"',
                text)
            with self.subTest(page=str(path.relative_to(root))):
                attributes = re.findall(
                    r'(?:src|href)="/assets/lessons/[^"]*\.svg(?:\?[^"]*)?"', text)
                self.assertEqual(len(attributes), len(refs),
                                 "a reference escaped the pattern")
                for ref, version in refs:
                    target = root / ref.lstrip("/")
                    self.assertTrue(target.is_file(), ref)
                    expected = hashlib.sha256(target.read_bytes()).hexdigest()[:8]
                    self.assertEqual(version, expected, ref)

    def test_every_served_page_carries_the_current_stylesheet_hash(self):
        root = pathlib.Path(REPO_ROOT)
        version = publish_lesson.css_version()
        self.assertTrue(version)
        pages = sorted(root.glob("**/index.html"))
        pages = [p for p in pages if ".git" not in p.parts]
        # 404.html ليست index.html فكانت خارج هذا الحارس، ومع ذلك ورقة الأنماط
        # المخدومة لها هي أيضًا: حذف قاعدة تعتمد عليها صفحة الخطأ يترك متصفحًا
        # يحتفظ بالورقة القديمة على شكل الزر القديم. فتُدخل القائمة صراحةً.
        pages.append(root / "404.html")
        self.assertGreaterEqual(len(pages), 22)
        for path in pages:
            with self.subTest(page=str(path.relative_to(root))):
                text = path.read_text(encoding="utf-8")
                links = re.findall(r'href="/assets/css/parmaga\.css(\?v=[0-9a-f]+)?"', text)
                self.assertTrue(links, "no stylesheet link")
                for query in links:
                    self.assertEqual(query, "?v=%s" % version)
                script = re.findall(
                    r'src="/assets/js/pwa-install\.js(\?v=[0-9a-f]+)?"', text)
                for query in script:
                    self.assertEqual(
                        query, "?v=%s" % publish_lesson.script_version())

COURSE_LESSON_RE = re.compile(
    r"^/courses/programming-ai-baccalaureate-2/term-1/chapter-\d\d/lesson-\d\d/$")
COURSE_UNIT_RE = re.compile(
    r"^/courses/programming-ai-baccalaureate-2/term-1/chapter-\d\d/$")
COURSE_PAGE_REL = os.path.join("courses", "programming-ai-baccalaureate-2", "index.html")


class _CoursePageParser(html.parser.HTMLParser):
    """يقرأ صفحة المنهج كما تُعرض: عنوان وحدة ثم صفوف دروسه تحته.

    الوحدة عنوان h3.home-unit-title كما في الرئيسة، لا صفًّا كصفوف الدروس،
    فالميّز هنا الوسم والصنف لا مسار الرابط وحده. الوحدة غير المنشورة عنوان
    بلا رابط، فتُقرأ بـhref = None.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.units = []
        self.loose = []
        self._in_main = 0
        self._heading = None
        self._row = None
        self._field = None
        self._text = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self._in_main += 1
            return
        if not self._in_main:
            return
        classes = (a.get("class") or "").split()
        if tag == "h3" and "home-unit-title" in classes:
            self.units.append({"href": None, "lessons": [], "label": "", "name": ""})
            self._heading = len(self.units) - 1
        elif tag == "a" and self._heading is not None and a.get("href"):
            if self.units[self._heading]["href"] is None:
                self.units[self._heading]["href"] = a["href"]
        elif tag == "a" and "lesson-picker-link" in classes and a.get("href"):
            self._row = {"href": a["href"], "code": "", "title": ""}
        elif tag == "span" and self._heading is not None and "home-unit-label" in classes:
            self._text = "label"
        elif tag == "span" and self._row is not None:
            if "lesson-picker-code" in classes:
                self._field = "code"
            elif "lesson-picker-title" in classes:
                self._field = "title"

    def handle_endtag(self, tag):
        if tag == "main":
            self._in_main = max(0, self._in_main - 1)
        elif tag == "h3":
            self._heading, self._text = None, None
        elif tag == "span":
            if self._text == "label":
                self._text = "name"
            self._field = None
        elif tag == "a":
            if self._row is not None:
                row, self._row, self._field = self._row, None, None
                if not COURSE_LESSON_RE.match(row["href"]):
                    return
                if self.units:
                    self.units[-1]["lessons"].append(row)
                else:
                    self.loose.append(row)
            elif self._text == "name":
                self._text = None

    def handle_data(self, data):
        if self._text == "label" and self._heading is not None:
            self.units[self._heading]["label"] += data
        elif self._text == "name" and self._heading is not None:
            self.units[self._heading]["name"] += data
        elif self._field and self._row is not None:
            self._row[self._field] += data


class CoursePageLessonListTests(unittest.TestCase):
    """صفحة المنهج: وحدات كعنوانات الرئيسة، ودروس كل وحدة تحتها روابط.

    الصفحة كانت 132 كلمة وأربعة روابط وحدات ولا رابط درس واحد، وكل درس منشور
    له صفحته. ثم كانت الوحدة صفًّا يلبس ثوب الدرس. هذه الحراسة تثبت الشكل
    الذي أقره المالك: عنوان h3 بالصنف نفسه الذي تستخدمه الرئيسة، تحته دروس
    وحدته هي بترتيبها المنشور وبعنوان إعدادها.
    """

    # السلسلتان المعتمدتان: تغيّرهما بغير قرار يفشل هنا.
    TITLE = "منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا 2027"
    DESCRIPTION = ("منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا 2027 "
                   "مجانًا: سبع وحدات على ترمين، والترم الأول منشور كاملًا في أربع "
                   "وحدات وأربعة عشر درسًا.")

    @property
    def page_path(self):
        return os.path.join(REPO_ROOT, COURSE_PAGE_REL)

    def _page(self):
        with open(self.page_path, encoding="utf-8") as f:
            return f.read()

    def _parse(self):
        parser = _CoursePageParser()
        parser.feed(self._page())
        parser.close()
        return parser

    def _published(self):
        """الدروس من الإعدادات: الوحدة ثم ترتيب رمز الدرس، مع عنوانه المعتمد."""
        by_chapter = {}
        configs = pathlib.Path(REPO_ROOT, "tools", "publish_configs")
        for path in sorted(configs.rglob("*.json")):
            config = publish_lesson.load_config(str(path))
            href = "/courses/%s/%s/%s/%s/" % (
                config["course"], config["term"], config["chapter"], config["lesson"])
            by_chapter.setdefault(config["chapter"], []).append(
                (config["displayNumber"], href, config["displayTitleAr"]))
        return {chapter: [(href, title) for _number, href, title in sorted(rows)]
                for chapter, rows in by_chapter.items()}

    def test_the_course_page_links_every_published_lesson(self):
        parser = self._parse()
        linked = [row["href"] for unit in parser.units for row in unit["lessons"]]
        expected = [href for rows in self._published().values() for href, _t in rows]
        self.assertEqual(len(expected), 14)
        self.assertEqual(parser.loose, [], "lesson row outside a unit")
        self.assertEqual(sorted(linked), sorted(expected))
        self.assertEqual(len(set(linked)), len(linked), "a lesson is linked twice")

    def test_each_unit_is_a_heading_with_its_own_lessons_in_published_order(self):
        published = self._published()
        parser = self._parse()
        units = parser.units
        self.assertEqual(len(units), 7, "four published units and three unpublished")
        for index, (chapter, unit_h1, _t, _d, _i, _c) in enumerate(publish_lesson.UNIT_COPY):
            label, name = unit_h1.split(": ", 1)
            unit = units[index]
            with self.subTest(unit=chapter):
                self.assertEqual(unit["href"],
                                 "/courses/programming-ai-baccalaureate-2/term-1/%s/" % chapter)
                self.assertEqual(unit["label"], label + ":")
                # المسافة بين الشارة والاسم جزء من النص المقروء، لا من الاسم.
                self.assertEqual(unit["name"].strip(), name)
                self.assertEqual([row["href"] for row in unit["lessons"]],
                                 [href for href, _t in published[chapter]])
                self.assertEqual([row["title"] for row in unit["lessons"]],
                                 [title for _h, title in published[chapter]])

    def test_the_unpublished_units_are_headings_with_no_link_and_no_lesson(self):
        """الترم الثاني بلا صفحة دروس، فلا رابط ولا صف: لا شيء يوهم بنقرة إلى 404."""
        units = self._parse().units
        self.assertEqual(len(units), 7)
        for unit in units[4:]:
            with self.subTest(unit=unit["label"]):
                self.assertIsNone(unit["href"])
                self.assertEqual(unit["lessons"], [])
                self.assertTrue(unit["label"].strip())
                self.assertTrue(unit["name"].strip())

    def test_lesson_rows_carry_the_title_and_no_description(self):
        parser = self._parse()
        rows = [row for unit in parser.units for row in unit["lessons"]]
        self.assertTrue(rows)
        for row in rows:
            self.assertTrue(row["title"].strip(), row["href"])
            self.assertTrue(row["code"].strip(), row["href"])
        text = self._page()
        self.assertNotIn("home-lesson-question", text)
        section = text.split('id="term-1"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("<img", section)

    def test_the_course_page_title_and_description_are_the_agreed_strings(self):
        text = self._page()
        titles = re.findall(r"<title>([^<]*)</title>", text)
        self.assertEqual(titles, [self.TITLE])
        self.assertNotIn("| برمجة", titles[0])
        self.assertIn('property="og:title" content="%s"' % self.TITLE, text)
        descriptions = re.findall(r'<meta name="description" content="([^"]*)"', text)
        self.assertEqual(descriptions, [self.DESCRIPTION])
        self.assertIn('property="og:description" content="%s"' % self.DESCRIPTION, text)
        # «مجانًا» خرج من العنوان، فيجب أن يبقى في الوصف، ومعه «بكالوريا».
        self.assertIn("بكالوريا", descriptions[0])
        self.assertIn("مجانًا", descriptions[0])
        self.assertLessEqual(len(descriptions[0]), publish_lesson.META_DESCRIPTION_MAX)
        self.assertLessEqual(len(titles[0]), 70)

    def test_the_committed_course_page_is_what_the_builder_writes(self):
        built = dict(publish_lesson.build_hub_pages())
        # build_hub_pages() يعيد الصفحة بسطور CRLF جاهزة للكتابة، فلا تحويل هنا.
        expected = built[publish_lesson.COURSE_PATH]
        with open(self.page_path, encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), expected)

class HubPageTitleTests(unittest.TestCase):
    """عناوين الترمين والوحدات الأربع: ست سلاسل معتمدة، مثبّتة هنا.

    صياغة «ثانية بكالوريا» خرجت بقرار: البحث يكتب «الصف الثاني بكالوريا»،
    والوحدة تحمل «البرمجة بكالوريا» بلا صفة الصف حتى لا يتجاوز عنوانها ما
    يعرضه مقتطف النتيجة. والوصف يستعمل «للصف الثاني الثانوي بكالوريا».
    """

    BASE = "/courses/programming-ai-baccalaureate-2/"

    TITLES = {
        BASE + "term-1/":
            "الترم الأول — البرمجة والذكاء الاصطناعي، الصف الثاني بكالوريا 2027",
        BASE + "term-2/":
            "الترم الثاني — البرمجة والذكاء الاصطناعي، الصف الثاني بكالوريا 2027",
        BASE + "term-1/chapter-01/":
            "الوحدة الأولى: تكنولوجيا المعلومات والمجتمع — البرمجة بكالوريا 2027",
        BASE + "term-1/chapter-02/":
            "الوحدة الثانية: الأمن السيبراني — البرمجة بكالوريا 2027",
        BASE + "term-1/chapter-03/":
            "الوحدة الثالثة: تطبيقات الويب — البرمجة بكالوريا 2027",
        BASE + "term-1/chapter-04/":
            "الوحدة الرابعة: تصميم الويب والوسائط — البرمجة بكالوريا 2027",
    }

    def _page(self, path):
        with open(os.path.join(REPO_ROOT, path.strip("/"), "index.html"), encoding="utf-8") as f:
            return f.read()

    def _descriptions(self, text):
        return re.findall(r'<meta name="description" content="([^"]*)"', text)

    def test_every_hub_title_matches_the_agreed_string(self):
        self.assertEqual(len(self.TITLES), 6)
        for path, expected in self.TITLES.items():
            with self.subTest(path=path):
                text = self._page(path)
                titles = re.findall(r"<title>([^<]*)</title>", text)
                self.assertEqual(titles, [expected])
                self.assertIn('property="og:title" content="%s"' % expected, text)
                self.assertNotIn("ثانية بكالوريا", titles[0])
                self.assertLessEqual(len(titles[0]), 70)

    def test_the_unit_titles_keep_their_unit_name_verbatim(self):
        for chapter, unit_h1, _t, _d, _i, _c in publish_lesson.UNIT_COPY:
            with self.subTest(chapter=chapter):
                label, name = unit_h1.split(": ", 1)
                self.assertEqual(self.TITLES[self.BASE + "term-1/" + chapter + "/"],
                                 "%s: %s — البرمجة بكالوريا 2027" % (label, name))

    def test_the_term_descriptions_use_the_grade_phrase_and_match_og(self):
        for path in (self.BASE + "term-1/", self.BASE + "term-2/"):
            with self.subTest(path=path):
                text = self._page(path)
                descriptions = self._descriptions(text)
                self.assertEqual(len(descriptions), 1)
                desc = descriptions[0]
                self.assertIn("للصف الثاني الثانوي بكالوريا", desc)
                self.assertNotIn("لثانية ثانوي بكالوريا", desc)
                self.assertIn('property="og:description" content="%s"' % desc, text)
                self.assertLessEqual(len(desc), publish_lesson.META_DESCRIPTION_MAX)

    def test_no_page_keeps_the_old_grade_phrase_in_its_description(self):
        for path in self.TITLES:
            with self.subTest(path=path):
                for desc in self._descriptions(self._page(path)):
                    # الصيغتان: «لثانية ثانوي بكالوريا» في الترمين، و«لثانية
                    # بكالوريا» وحدها في وصف الوحدة الثانية. كلتاهما صيغة صف
                    # لا يكتبها البحث، فالثانية كانت أسهل ما يُنسى.
                    self.assertNotIn("لثانية ثانوي بكالوريا", desc)
                    self.assertNotIn("لثانية بكالوريا", desc)
                    self.assertLessEqual(len(desc), publish_lesson.META_DESCRIPTION_MAX)

    def test_the_unpublished_term_2_unit_titles_use_the_same_phrasing(self):
        """لا صفحة تعرضها اليوم، فتثبيتها هنا هو ما يمنع أن تُنسى.

        أول درس يُنشر في الترم الثاني يصنع صفحات وحداته بهذه العناوين، ولن
        يكون أحد ينظر في هذا الملف يومها.
        """
        self.assertEqual(len(publish_lesson.TERM2_UNIT_COPY), 3)
        for chapter, _unit_h1, unit_title, _d, _i, _c in publish_lesson.TERM2_UNIT_COPY:
            with self.subTest(chapter=chapter):
                self.assertTrue(unit_title.endswith("— البرمجة بكالوريا 2027"), unit_title)
                self.assertNotIn("ثانية بكالوريا", unit_title)
                self.assertLessEqual(len(unit_title), 70)

class TermTwoIndexableTests(unittest.TestCase):
    """الترم الثاني في الفهرس: أُخرج بوسم noindex ثم أُعيد بطلب المالك.

    الحارس الذي كان يفشل يوم يصير للترم الثاني درس منشور والصفحة لا تزال noindex
    أُزيل مع الوسم نفسه، لا لأنه ضعف: لم يبقَ ما يحرسه بعد أن عادت الصفحة إلى
    sitemap.xml. والسبب في ADR-0034 ملحق 1: تصدير Search Console أظهر 23 عنوانًا
    مفهرسًا و10 غير مفهرسة، ولا تُسحب صفحة من الفهرس والموقع في هذه السن. والقاعدة
    نفسها باقية في الأداتين، ويحرسها الاختبار الأخير هنا على صفحة تحمل الوسم.
    """

    REL = os.path.join("courses", "programming-ai-baccalaureate-2", "term-2", "index.html")

    def test_term_2_is_indexable_and_in_the_sitemap(self):
        with open(os.path.join(REPO_ROOT, self.REL), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("noindex", text)
        with open(os.path.join(REPO_ROOT, "sitemap.xml"), encoding="utf-8") as f:
            self.assertIn("https://parmaga.com" + publish_lesson.TERM2_PATH, f.read())

    def test_no_hub_page_carries_noindex(self):
        for path, html in publish_lesson.build_hub_pages():
            with self.subTest(path=path):
                self.assertNotIn("noindex", html)

    def test_the_home_page_links_the_term_2_page(self):
        with open(os.path.join(REPO_ROOT, "index.html"), encoding="utf-8") as f:
            self.assertIn('href="%s"' % publish_lesson.TERM2_PATH, f.read())

    def test_the_course_page_links_the_term_2_page_too(self):
        with open(os.path.join(REPO_ROOT, "courses", "programming-ai-baccalaureate-2",
                               "index.html"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn('href="%s"' % publish_lesson.TERM2_PATH, text)
        self.assertIn('href="%s"' % publish_lesson.TERM_PATH, text)

    def test_terms_and_units_read_as_buttons(self):
        """طلب المالك: الترم والوحدة في صفحة المنهج زرّان، لا سطران بلا شكل رابط."""
        with open(os.path.join(REPO_ROOT, "courses", "programming-ai-baccalaureate-2",
                               "index.html"), encoding="utf-8") as f:
            text = f.read()
        for path in (publish_lesson.TERM_PATH, publish_lesson.TERM2_PATH):
            self.assertIn('class="hub-nav-primary" href="%s"' % path, text)
        for chapter in ("chapter-01", "chapter-02", "chapter-03", "chapter-04"):
            self.assertIn('class="hub-nav-secondary" href="%s%s/"'
                          % (publish_lesson.TERM_PATH, chapter), text)

    def test_a_page_carrying_the_tag_would_still_leave_the_sitemap(self):
        """القاعدة باقية ولو لم تحملها صفحة اليوم: الوسم في الصفحة هو ما يُخرجها."""
        pages = publish_lesson.build_hub_pages()
        self.assertIn(publish_lesson.TERM2_PATH,
                      [path for path, _html in publish_lesson.indexable_hub_pages(pages)])
        tagged = [(path, html + publish_lesson.NOINDEX_META) for path, html in pages]
        self.assertNotIn(publish_lesson.TERM2_PATH,
                         [path for path, _html in publish_lesson.indexable_hub_pages(tagged)])


class LearningResourceShapeTests(unittest.TestCase):
    """مورد الدرس بعد إخراج hasPart: لا يصف أقسامه مرتين، ولا يبقى رقيقًا.

    ADR-0032 ملحق 6: hasPart كانت تُعيد عناوين الأقسام نفسها التي تحملها
    teaches، مرة نصوصًا ومرة WebPageElement باسم ورابط مرساة. والمراسي في
    الصفحة نفسها، فلا شيء يُفقد بإخراجها. هذا الاختبار يثبت أن الوصف باقٍ:
    teaches والأقسام، والمدة، والكلمات المفتاحية، والإحالة إلى المقرر.
    """

    REQUIRED = ("name", "description", "url", "inLanguage", "accessMode",
                "learningResourceType", "educationalLevel", "teaches", "isPartOf")

    def _resources(self):
        for url, blocks in publish_lesson.schema_blocks().items():
            if "/lesson-" not in url:
                continue
            for node in _walk_nodes(blocks):
                if node.get("@type") == "LearningResource":
                    yield url, node

    def test_no_lesson_resource_carries_has_part(self):
        seen = 0
        for url, node in self._resources():
            with self.subTest(url=url):
                self.assertNotIn("hasPart", node)
                seen += 1
        self.assertEqual(seen, 14)

    def test_every_lesson_resource_keeps_its_description_of_contents(self):
        for url, node in self._resources():
            with self.subTest(url=url):
                for field in self.REQUIRED:
                    self.assertIn(field, node, "%s: missing %s" % (url, field))
                self.assertTrue(node["teaches"], url)
                self.assertTrue(node["teaches"] == list(dict.fromkeys(node["teaches"])),
                                "%s: teaches repeats a title" % url)
                self.assertRegex(node.get("timeRequired", ""), r"^PT\d+M")
