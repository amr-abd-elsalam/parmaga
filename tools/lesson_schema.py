"""حقول مخطط الدرس من بيانات الصفحة نفسها، بلا قيمة مخترعة.

المصادر كلها موجودة أصلًا: عناوين الشرائح من نص كل صفحة، ومدة الاستماع من
ملفات الشرح الصوتي المنشورة مع الدرس، والمصطلحات من شرائح القاموس التي تحمل
اسمها في نص بديل الصورة.

numberOfPages أُخرجت بقرار المالك: ليست خاصية في LearningResource (مكانها
Book)، ومُحقِّق schema.org يعدّها UNKNOWN_FIELD، فلا تبقى في الصفحة. لا يُكتب هنا نص جديد،
ولا تُضاف صفحة لا تحتوي هذه المصادر.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_GLOB = os.path.join(
    REPO_ROOT, "tools", "publish_configs", "programming-ai-baccalaureate-2",
    "term-1", "chapter-0*", "lesson-*.json")
SCHEMA_BLOCKS_PATH = os.path.join(REPO_ROOT, "tools", "schema_blocks.json")
VIDEOS_PATH = os.path.join(REPO_ROOT, "tools", "lesson_videos.json")
SITE = "https://parmaga.com"

# أسماء شرائح القاموس تختلف بين الدروس، وهذه هي الصيغ التي وردت فعلًا في
# نصوص الصور البديلة. لا تُضاف صيغة لم تُرصد.
GLOSSARY_LABELS = ("مصطلحات", "قاموس", "كلمات لازم تعرفها", "كلمات تحتاج أن تعرف")


def lesson_route(config):
    return "/courses/%s/%s/%s/%s/" % (
        config["course"], config["term"], config["chapter"], config["lesson"])


def lesson_dir(config):
    return os.path.join(REPO_ROOT, "assets", "lessons", config["course"],
                        config["term"], config["chapter"], config["lesson"])


def section_titles(config):
    """عناوين الأقسام: أول سطر عربي في كل شريحة، بترتيبها، بلا صفحة الغلاف."""
    sections = []
    for page in config["pages"]:
        if page.get("role") == "opening":
            continue
        title = next((item["text"].strip() for item in page["transcript"]
                      if item.get("lang") == "ar" and item["text"].strip()), "")
        if title:
            sections.append((title, page["htmlId"]))
    return sections


def audio_seconds(config):
    """مجموع مدة ملفات الشرح العربي المنشورة مع الدرس، بالثواني."""
    total = 0.0
    for path in sorted(glob.glob(os.path.join(lesson_dir(config), "audio", "*-ar.m4a"))):
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True).stdout.strip()
        total += float(out or 0)
    return int(round(total))


def iso_duration(seconds):
    if not seconds:
        return None
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    out = "PT"
    if hours:
        out += "%dH" % hours
    if minutes:
        out += "%dM" % minutes
    if secs or out == "PT":
        out += "%dS" % secs
    return out


def glossary_terms(config):
    """مصطلحات من شرائح القاموس، بقاعدة تُبقي المصطلح وتطرح الشرح.

    يُقبل السطر مصطلحًا في ثلاث حالات فقط، وكلها مقروءة من النص نفسه:
    سطر «مصطلح: شرح» أو «مصطلح — شرح»، أو سطر قصير يحمل حروفًا لاتينية
    (المصطلح ثنائي اللغة في هذه الشرائح)، أو سطر قصير يليه سطر تعريف.
    ما لا يقع في هذه الحالات يُترك، فلا يُخترع مصطلح من جملة شرح.
    """
    terms = []
    for page in config["pages"]:
        label = page.get("descriptionAr", "")
        if not any(mark in label for mark in GLOSSARY_LABELS):
            continue
        lines = [item["text"].strip() for item in page["transcript"]
                 if item.get("lang") == "ar" and item["text"].strip()]
        for index, text in enumerate(lines):
            if text == label or any(mark in text for mark in GLOSSARY_LABELS):
                continue
            following = lines[index + 1] if index + 1 < len(lines) else ""
            match = re.match(r"^(?:\d+\.\s*)?([^:—]{2,45}?)\s*[:—]\s*(\S.*)$", text)
            has_latin = bool(re.search(r"[A-Za-z]", text))
            if match and has_latin and len(match.group(2)) > 15:
                candidate = match.group(1)
            elif len(text) <= 45 and has_latin:
                candidate = text
            elif len(text) <= 45 and re.match(r"^(ال)?تعريف", following):
                candidate = text
            else:
                continue
            candidate = re.sub(r"^\d+\.\s*", "", candidate.strip(" .،؛-–"))
            if 2 <= len(candidate) <= 45 and candidate not in terms:
                terms.append(candidate)
    return terms


def schema_fields(config):
    titles = section_titles(config)
    unique = list(dict.fromkeys(title for title, _anchor in titles))
    route = lesson_route(config)
    # hasPart خرج: كان يعيد عناوين الأقسام نفسها مرتين، مرة نصوصًا في teaches
    # ومرة WebPageElement باسم ورابط مرساة لكل قسم. والمراسي في الصفحة نفسها،
    # وteaches يقول ما تحتويه، فلا شيء يُفقد بإخراجه.
    fields = {
        "teaches": unique,
    }
    duration = iso_duration(audio_seconds(config))
    if duration:
        fields["timeRequired"] = duration
    terms = glossary_terms(config)
    if terms:
        fields["keywords"] = terms
    return fields


def video_entry(config):
    if not os.path.isfile(VIDEOS_PATH):
        return None
    with open(VIDEOS_PATH, encoding="utf-8") as handle:
        data = json.load(handle)
    return data.get("lessons", {}).get(
        "%s/%s" % (config["chapter"], config["lesson"]))


def video_node(config, route):
    """VideoObject من بيانات حقيقية وحدها: العنوان من oEmbed، وتاريخ النشر من
    تغذية قائمة يوتيوب، والملصق نسخة محلية نخدمها بأنفسنا.

    duration ليست في أي مصدر متاح بلا YouTube Data API، فلا تُكتب: قيمة
    مخترعة في مخطَّط منشور أسوأ من حقل ناقص.
    """
    entry = video_entry(config)
    if not entry:
        return None
    url = SITE + route
    return {
        "@type": "VideoObject",
        "@id": url + "#video",
        "name": entry["title"],
        "description": config["metaDescriptionAr"],
        "thumbnailUrl": SITE + "/" + entry["poster"].lstrip("/"),
        "uploadDate": entry["uploadDate"],
        "contentUrl": "https://www.youtube.com/watch?v=" + entry["videoId"],
        "embedUrl": "https://www.youtube-nocookie.com/embed/" + entry["videoId"],
        "inLanguage": "ar",
        "isPartOf": {"@id": url + "#resource"},
    }


def lesson_configs():
    return [json.load(open(path, encoding="utf-8")) for path in sorted(glob.glob(CONFIG_GLOB))]


def sync(write=False):
    blocks = json.load(open(SCHEMA_BLOCKS_PATH, encoding="utf-8"))
    report = []
    for config in lesson_configs():
        route = lesson_route(config)
        entries = blocks.get(route)
        if not entries:
            continue
        fields = schema_fields(config)
        video = video_node(config, route)
        for entry in entries:
            graph = [node for node in (entry.get("@graph") or [])
                     if node.get("@type") != "VideoObject"]
            for node in graph:
                if node.get("@type") == "LearningResource":
                    # الحقول التي أُخرجت من المولّد تُزال من الكتلة المنشورة،
                    # وإلا بقيت في الملف بعد أن تُرك التوليد.
                    node.pop("numberOfPages", None)
                    node.pop("hasPart", None)
                    node.update(fields)
            if video:
                graph.append(video)
            entry["@graph"] = graph
        report.append((route, len(fields["teaches"]),
                       len(fields.get("keywords", [])), fields.get("timeRequired")))
    if write:
        with open(SCHEMA_BLOCKS_PATH, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(blocks, ensure_ascii=False, indent=1) + "\n")
    return report


def main(argv):
    parser = argparse.ArgumentParser(prog="lesson_schema.py")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--terms", action="store_true", help="اطبع المصطلحات لكل درس")
    args = parser.parse_args(argv)
    if args.terms:
        for config in lesson_configs():
            print(config["lesson"], "|", " · ".join(glossary_terms(config)[:12]))
        return 0
    for route, teaches, terms, duration in sync(write=args.write):
        print("%s teaches=%d keywords=%d time=%s"
              % (route, teaches, terms, duration))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
