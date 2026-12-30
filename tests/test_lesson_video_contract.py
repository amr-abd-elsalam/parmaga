# -*- coding: utf-8 -*-
"""عقد فيديو الدرس: واجهة بملصق محلي، ولا شيء من يوتيوب قبل الضغط، ولا طباعة.

الفيديو نفسه على يوتيوب، والصفحة لا تطلب منه شيئًا في التحميل الأول: لا إطار،
ولا سكربت، ولا صورة من نطاقه. والملصق ملف لنا، والضغطة وحدها تُنشئ الإطار.
"""
import json
import os
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COURSE = "programming-ai-baccalaureate-2"
TERM = "term-1"
DATA_PATH = ROOT / "tools" / "lesson_videos.json"
CSS_PATH = ROOT / "assets" / "css" / "parmaga.css"
CONFIG_GLOB = "tools/publish_configs/%s/%s/chapter-0*/lesson-*.json" % (COURSE, TERM)


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def lesson_html(chapter, lesson):
    return ROOT / "courses" / COURSE / TERM / chapter / lesson / "index.html"


def unit_html(chapter):
    return ROOT / "courses" / COURSE / TERM / chapter / "index.html"


def configs():
    return [json.loads(read(path)) for path in sorted(ROOT.glob(CONFIG_GLOB))]


class TestFacade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(read(DATA_PATH))
        cls.html = read(lesson_html("chapter-01", "lesson-01"))

    def test_no_third_party_anything_before_the_press(self):
        # المخطَّط يذكر عنوان التضمين نصًّا (VideoObject)، لكن الصفحة لا تحمّل
        # منه شيئًا: لا إطار، ولا سمة src إلى يوتيوب، ولا صورة من نطاقه.
        self.assertNotIn("<iframe", self.html)
        self.assertNotIn('src="https://www.youtube', self.html)
        self.assertNotIn('src="https://i.ytimg.com', self.html)
        self.assertNotIn('src="https://img.youtube.com', self.html)

    def test_poster_is_ours_and_small(self):
        match = re.search(
            r'<img class="lesson-video-poster" data-src="(/assets/images/videos/[0-9A-Za-z_-]+\.webp)"'
            r' width="(\d+)" height="(\d+)" alt="" decoding="async">',
            self.html)
        self.assertIsNotNone(match, "واجهة الفيديو بلا ملصق محلي")
        path = ROOT / match.group(1).lstrip("/")
        self.assertTrue(path.is_file(), path)
        self.assertLess(path.stat().st_size, 80 * 1024, "الملصق أثقل من 80KB")
        self.assertEqual((match.group(2), match.group(3)), ("1280", "720"))

    def test_facade_reads_its_video_id_from_the_data_file(self):
        entry = self.data["lessons"]["chapter-01/lesson-01"]
        self.assertIn('data-video-id="%s"' % entry["videoId"], self.html)
        self.assertIn('data-video-play', self.html)

    def test_block_sits_above_the_slides(self):
        self.assertLess(self.html.index('class="lesson-video"'),
                        self.html.index('class="lesson-pages"'))

    def test_every_lesson_has_its_own_facade(self):
        for config in configs():
            key = "%s/%s" % (config["chapter"], config["lesson"])
            entry = self.data["lessons"].get(key)
            self.assertIsNotNone(entry, key)
            html = read(lesson_html(config["chapter"], config["lesson"]))
            self.assertIn('data-video-id="%s"' % entry["videoId"], html, key)
            self.assertIn(entry["poster"], html, key)
            self.assertNotIn("<iframe", html, key)
            self.assertNotIn('src="https://www.youtube', html, key)

    def test_the_block_does_not_print(self):
        css = read(CSS_PATH)
        block = css[css.index("@media print {"):]
        self.assertIn(".page-lesson .lesson-video", block)

    def test_poster_is_not_requested_before_load(self):
        # الملصق يُثبَّت بعد load وحده، فلا يزيد عدد الطلبات قبل الحدث ولا بايتاته.
        self.assertNotRegex(self.html, r'<img class="lesson-video-poster" src=')
        self.assertIn('requestIdleCallback', self.html)

    def test_the_inline_script_creates_the_frame_on_press_only(self):
        script = self.html[self.html.rindex("<script>"):]
        self.assertIn("data-video-play", script)
        self.assertIn("createElement('iframe')", script)
        self.assertIn("youtube-nocookie.com/embed/", script)


class TestUnitPlaylist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(read(DATA_PATH))

    def test_every_unit_page_links_its_playlist(self):
        for chapter, playlist in self.data["units"].items():
            html = read(unit_html(chapter))
            self.assertIn("https://www.youtube.com/playlist?list=%s" % playlist, html, chapter)
            self.assertIn('target="_blank" rel="noopener"', html, chapter)

    def test_playlist_sits_at_the_top_as_a_video_card(self):
        # الطلب: القائمة في أعلى صفحة الوحدة وبشكل الفيديو نفسه، لا رابطًا أسفل الصفحة.
        for chapter in self.data["units"]:
            html = read(unit_html(chapter))
            self.assertLess(html.index('class="lesson-video-facade"'),
                            html.index('class="home-lesson-grid"'), chapter)
            self.assertIn('class="lesson-video-poster"', html, chapter)
            self.assertIn("/assets/images/videos/playlist-%s.webp" % chapter, html, chapter)
            self.assertNotIn('class="hub-playlist"', html, chapter)

    def test_no_playlist_on_a_lesson_page(self):
        html = read(lesson_html("chapter-01", "lesson-01"))
        self.assertNotIn("youtube.com/playlist", html)


class TestVideoObject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(read(DATA_PATH))
        html = read(lesson_html("chapter-01", "lesson-01"))
        blocks = re.findall(r'<script type="application/ld\+json">\n(.*?)\n</script>', html, re.S)
        graph = []
        for block in blocks:
            graph.extend(json.loads(block.replace("<\\/", "</")).get("@graph") or [])
        cls.nodes = [node for node in graph if node.get("@type") == "VideoObject"]

    def test_one_video_node(self):
        self.assertEqual(len(self.nodes), 1)

    def test_fields_come_from_the_data_file(self):
        node = self.nodes[0]
        entry = self.data["lessons"]["chapter-01/lesson-01"]
        self.assertEqual(node["name"], entry["title"])
        self.assertEqual(node["uploadDate"], entry["uploadDate"])
        self.assertEqual(node["contentUrl"], "https://www.youtube.com/watch?v=" + entry["videoId"])
        self.assertEqual(node["embedUrl"], "https://www.youtube-nocookie.com/embed/" + entry["videoId"])
        self.assertEqual(node["thumbnailUrl"],
                         "https://parmaga.com/" + entry["poster"].lstrip("/"))

    def test_no_invented_fields(self):
        node = self.nodes[0]
        # المدة ليست في أي مصدر متاح بلا YouTube Data API، فلا تُكتب.
        self.assertNotIn("duration", node)
        for key in ("name", "description", "thumbnailUrl", "uploadDate", "contentUrl", "embedUrl"):
            self.assertTrue(node.get(key), key)

    def test_every_lesson_carries_its_node(self):
        for config in configs():
            html = read(lesson_html(config["chapter"], config["lesson"]))
            self.assertEqual(html.count('"@type": "VideoObject"'), 1,
                             "%s/%s" % (config["chapter"], config["lesson"]))


    def test_no_note_under_the_video(self):
        # طلب صاحب الموقع: لا سطر تفسيري تحت الفيديو. الملصق وزر التشغيل يكفيان.
        for config in configs():
            html = read(lesson_html(config["chapter"], config["lesson"]))
            self.assertNotIn("lesson-video-note", html,
                             "%s/%s" % (config["chapter"], config["lesson"]))

if __name__ == "__main__":
    unittest.main()
