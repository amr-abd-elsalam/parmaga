#!/usr/bin/env python3
"""Parmaga lesson publication tool.

Commands:
  inventory <config> --output <path>        Build manifest.json from SVG assets + config.
  render    <config> --output-dir <path>    Build index.html and context.md.
  patch     <config> --output-dir <path>    Produce patched root index.html and sitemap.xml.
  verify    <config>                        Run verify_lesson.py against the repository.
  all       <config>                        Run inventory, render, patch, verify in order.

Idempotent and fail-safe: every write is prepared in /tmp, compared, then moved.
Never reads or writes parmaga-content. Never re-implements verify_lesson checks;
imports verify_lesson and calls its scan_security.

Common options:
  --in-place     Write to canonical repository paths instead of --output-dir.
  --force        Write even if the target file already has identical content.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from html import escape as html_escape
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(REPO_ROOT, "tools")
# تاريخ الصفحة يُقرأ من المستودع الحقيقي حتى حين يُعاد توجيه REPO_ROOT في اختبار،
# وإلا صار `datePublished` غائبًا في نسخة الاختبار وحده.
HISTORY_ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import normalize_rtl_svg  # noqa: E402
import verify_lesson  # noqa: E402

# السنة الدراسية التي تظهر في العناوين: ثابت واحد يقرأه كل نص يطبع سنة.
# تغييره في سبتمبر تدخّل مقصود، لا صدفة: الحارس أدناه يفشل إذا تأخر.
ACADEMIC_YEAR = "2027"

# رتبة ذيل الوصف مختارة لكل درس صراحةً، لا بالطول وحده: نزول درس من الرتبة
# الأولى يفقد عدد الصفحات وشرط اللغتين، فلا يصح أن يقع صامتًا.
DESCRIPTION_TIERS = {
    "1-1": 1, "1-2": 2, "1-3": 1, "1-4": 2,
    "2-1": 1, "2-2": 1, "2-3": 2,
    "3-1": 1, "3-2": 1, "3-3": 3,
    "4-1": 1, "4-2": 1, "4-3": 1, "4-4": 2,
}

META_DESCRIPTION_MAX = 158


def academic_year_for(today):
    """السنة الدراسية التي تُختم بامتحانها، بحدّ 1 سبتمبر."""
    return str(today.year + 1 if (today.month, today.day) >= (9, 1) else today.year)


def assert_academic_year(today=None):
    """حارس البناء: لا يُبنى عنوان بسنة متأخرة عن السنة الدراسية الجارية."""
    if today is None:
        today = datetime.date.today()
    current = academic_year_for(today)
    if int(ACADEMIC_YEAR) < int(current):
        raise SystemExit(
            "build: ACADEMIC_YEAR=%s is behind the academic year %s on %s; "
            "roll the constant and record the roll in the ledger"
            % (ACADEMIC_YEAR, current, today))


def lesson_page_title(config, grade_label):
    """عنوان صفحة الدرس: الرمز، ثم اسم الدرس، ثم المادة والصف والسنة."""
    return "شرح الدرس %s: %s | برمجة %s %s" % (
        config["displayNumber"], config["displayTitleAr"], grade_label, ACADEMIC_YEAR)


def lesson_meta_description(config, grade_label):
    """وصف الصفحة: النص المعتمد إن وُجد، وإلا سؤال الدرس وذيل رتبته.

    الأوصاف الأربعة عشر اعتمدها المالك نصًّا، فصارت بيانات في الإعداد نفسه:
    لا تُعاد صياغتها عند النشر، ولا تُشتق من سؤال الدرس بعد اليوم.
    """
    approved = config.get("metaDescriptionAr")
    if approved:
        if len(approved) > META_DESCRIPTION_MAX:
            raise SystemExit(
                "build: approved description for lesson %s is %d chars (max %d)"
                % (config["displayNumber"], len(approved), META_DESCRIPTION_MAX))
        print("meta: lesson %s approved, %d chars" % (config["displayNumber"], len(approved)))
        return approved
    code = config["displayNumber"]
    # الرتبة المسجّلة تحكم حيث وُجدت، فلا تتغيّر وصفًا منشورًا. ودرس جديد بلا
    # رتبة يأخذ أول رتبة يتّسع لها الوصف: الجدول اليدوي يتأخر دائمًا عن الدروس
    # الجديدة، وتوقّف النشر لأجله عطل لا حارس.
    tier = DESCRIPTION_TIERS.get(code)
    tails = {
        1: " \u2014 الدرس %s، %s، %d صفحة بالعربية والإنجليزية."
           % (code, grade_label, config["declaredPageCount"]),
        2: " \u2014 الدرس %s، %s." % (code, grade_label),
        3: " (الدرس %s)" % code,
    }
    if tier is None:
        for candidate in (1, 2, 3):
            if len(config["pivotQuestionAr"] + tails[candidate]) <= META_DESCRIPTION_MAX:
                tier = candidate
                break
        else:
            raise SystemExit(
                "build: no description tier fits lesson %s within %d chars"
                % (code, META_DESCRIPTION_MAX))
    text = config["pivotQuestionAr"] + tails[tier]
    if len(text) > META_DESCRIPTION_MAX:
        raise SystemExit(
            "build: description for lesson %s is %d chars at tier %d (max %d)"
            % (code, len(text), tier, META_DESCRIPTION_MAX))
    print("meta: lesson %s tier %d, %d chars" % (code, tier, len(text)))
    return text


SCHEMA_BLOCKS_PATH = os.path.join(TOOLS_DIR, "schema_blocks.json")


CSS_LINK_RE = re.compile(r'href="/assets/css/parmaga\.css(?:\?v=[0-9a-f]+)?"')

# سكربت التثبيت بلا بصمة يبقى على حافة Cloudflare أربع ساعات بعد كل تعديل:
# تغيير JavaScript وحده لا يراه الزائر. فتُختم بصمته كما تُختم الورقة، من
# الملف نفسه وفي مسار الختم الواحد، لا بخطوة يدوية ثانية.
SCRIPT_LINK_RE = re.compile(r'src="/assets/js/pwa-install\.js(?:\?v=[0-9a-f]+)?"')
# كل سكربت في الصفحة، لا سكربت التثبيت وحده: العارض يتغيّر كثيرًا ويُخدَم بأربع ساعات.
JS_SRC_RE = re.compile(r'src="(/assets/js/([A-Za-z0-9_.-]+\.js))(?:\?v=[0-9a-f]+)?"')

# سنة الحقوق في التذييل تُطبع من الثابت الواحد ACADEMIC_YEAR، لا من رقم مكتوب
# في أربعة مواضع. والنمط يمسك أي سنة رباعية قبل «©» داخل تذييل الموقع، فتصحيح
# الرقم في مكان واحد يكفي ويصل إلى كل صفحة.
FOOTER_YEAR_RE = re.compile(r'(\d{4})( © <span class="footer-name">)')

# صفحات الدروس تُخدَم بأربع ساعات، فبلا بصمة يبقى الغلاف القديم في متصفح القارئ
# ساعات بعد تغييره ولا حيلة في الخادم. فكل مرجع SVG يحمل بصمة ملفه نفسه: تغيير
# الصفحة يغيّر رابطها، والصفحات التي لم تتغيّر تحتفظ ببصمتها.
LESSON_SVG_RE = re.compile(r'(src|href)="(/assets/lessons/[^"?#]+\.svg)(?:\?v=[0-9a-f]+)?"')
_SVG_HASH_CACHE = {}


def css_version():
    """بصمة ورقة الأنماط: مصدر واحد لكل صفحة تربطها، فلا تُنسى صفحة."""
    path = Path(REPO_ROOT) / "assets" / "css" / "parmaga.css"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8] if path.is_file() else ""


def script_version(name="pwa-install.js"):
    """بصمة سكربت من الملف المخدوم نفسه: نفس مبدأ الورقة."""
    path = Path(REPO_ROOT) / "assets" / "js" / name
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8] if path.is_file() else ""


def stamp_css_version(html, version=None):
    """يضع البصمة الحالية في كل رابط للورقة، ويصلح رابطًا بلا بصمة أو ببصمة قديمة."""
    version = version or css_version()
    return CSS_LINK_RE.sub('href="/assets/css/parmaga.css?v=%s"' % version, html)


def stamp_script_version(html, version=None):
    """بصمة لكل سكربت في وسوم الصفحة، فلا تُخدَم نسخة قديمة بعد تعديله.

    `version` يخصّ سكربت التثبيت وحده، ويبقى لبقية السكربتات بصمتها من ملفها."""
    pinned = version or script_version()

    def replace(match):
        path, name = match.group(1), match.group(2)
        stamp = pinned if name == "pwa-install.js" else script_version(name)
        if not stamp:
            return 'src="%s"' % path
        return 'src="%s?v=%s"' % (path, stamp)

    return JS_SRC_RE.sub(replace, html)


def audio_version(config):
    """بصمة صوت الدرس: sha256 فوق أسماء ملفاته وبصماتها، فيتغيّر الرقم مع أي تعديل."""
    directory = Path(REPO_ROOT) / "assets" / "lessons" / config["course"] / config["term"] \
        / config["chapter"] / config["lesson"] / "audio"
    if not directory.is_dir():
        return ""
    digest = hashlib.sha256()
    for item in sorted(directory.iterdir()):
        if not item.is_file():
            continue
        digest.update(item.name.encode("utf-8"))
        digest.update(b":")
        digest.update(hashlib.sha256(item.read_bytes()).hexdigest().encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()[:8]


def svg_version(path):
    """بصمة ملف SVG من القرص، مخزّنة في الجلسة: الصفحة الواحدة تكرّره عشرات المرات."""
    key = (str(REPO_ROOT), path)
    cached = _SVG_HASH_CACHE.get(key)
    if cached is not None:
        return cached
    full = Path(REPO_ROOT) / path.lstrip("/")
    value = hashlib.sha256(full.read_bytes()).hexdigest()[:8] if full.is_file() else ""
    _SVG_HASH_CACHE[key] = value
    return value


def stamp_svg_versions(html):
    """يضع بصمة كل ملف في مرجعه، فلا يُخدَم غلاف قديم بعد تغييره."""
    def replace(match):
        attr, path = match.group(1), match.group(2)
        value = svg_version(path)
        if not value:
            return '%s="%s"' % (attr, path)
        return '%s="%s?v=%s"' % (attr, path, value)
    return LESSON_SVG_RE.sub(replace, html)


def stamp_footer_year(html, year=None):
    """يضع السنة الدراسية الجارية في تذييل الصفحة، فلا يبقى رقم مكتوب بيد."""
    year = year or ACADEMIC_YEAR
    return FOOTER_YEAR_RE.sub(lambda m: year + m.group(2), html)


def stamp_versions(html, css_v=None, js_v=None):
    """الختم من مكان واحد: الورقة والسكربت والسنة وصور الدروس معًا."""
    stamped = stamp_footer_year(stamp_script_version(stamp_css_version(html, css_v), js_v))
    return stamp_sw_build(stamp_svg_versions(stamped))


_STATIC_SCHEMA_ROUTES = {"index.html": "/", "terms/index.html": "/terms/"}
_LD_BLOCK = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)


def course_counts():
    """(وحدات الترم الأول, دروسه, وحدات الترم الثاني, دروسه) من الإعدادات نفسها."""
    units = {"term-1": set(), "term-2": set()}
    lessons = {"term-1": 0, "term-2": 0}
    for path in glob.glob(os.path.join(TOOLS_DIR, "publish_configs", "**", "*.json"),
                          recursive=True):
        config = load_config(path)
        term = config["term"]
        if term in units:
            units[term].add(config["chapter"])
            lessons[term] += 1
    # وحدات الترم الثاني لا إعدادات لها بعد، فعددها من منهج المقرر نفسه:
    # كل الوحدات في syllabusSections ناقص ما نُشر منها في الترم الأول.
    with open(SCHEMA_BLOCKS_PATH, encoding="utf-8") as handle:
        blocks = json.load(handle)
    total = 0
    for entries in blocks.values():
        for block in entries:
            for node in block.get("@graph", []):
                if node.get("@type") == "Course" and node.get("syllabusSections"):
                    total = max(total, len(node["syllabusSections"]))
    term2_units = max(total - len(units["term-1"]), 0)
    return (len(units["term-1"]), lessons["term-1"], term2_units, lessons["term-2"])


def course_description():
    """وصف المقرر من عدد ما نُشر فعلًا.

    الجملة القديمة كانت تقول إن الترم الثاني «لم يُنشر بعد»، وهي تصير كذبًا في
    أول يوم يُنشر فيه درس منه، وتُكرَّر على كل صفحة. فتُحسب من الإعدادات:
    ما دام عدده صفرًا قيلت الجملة، وأول ما يصير عددًا قيل العدد.
    """
    units_1, lessons_1, units_2, lessons_2 = course_counts()
    text = ("منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي في نظام البكالوريا "
            "المصرية، سبع وحدات موزعة على ترمين: الترم الأول %s و%s"
            % (_ar_count(units_1, "وحدة", "وحدتان", "وحدات"),
               _ar_count(lessons_1, "درس", "درسان", "دروس")))
    if lessons_2 == 0:
        return text + "، والترم الثاني %s لم تُنشر بعد." % _ar_count(
            units_2, "وحدة", "وحدتان", "وحدات")
    return text + "، والترم الثاني %s و%s." % (
        _ar_count(units_2, "وحدة", "وحدتان", "وحدات"),
        _ar_count(lessons_2, "درس", "درسان", "دروس"))


def _ar_count(n, one, two, many):
    """العدد ومعدوده بالعربية: 1 وحدة، 2 وحدتان، 3 وحدات، 14 درسًا."""
    if n == 1:
        return "%d %s" % (n, one)
    if n == 2:
        return two
    if n <= 10:
        return "%d %s" % (n, many)
    return "%d %sًا" % (n, one)


def sync_course_description():
    """وصف المقرر في كل عقدة Course يُكتب من الحساب، فلا يبقى رقم مكتوب بيد."""
    text = course_description()
    path = SCHEMA_BLOCKS_PATH
    with open(path, encoding="utf-8") as handle:
        blocks = json.load(handle)
    changed = 0
    for url, entries in blocks.items():
        for block in entries:
            for node in block.get("@graph", []):
                if node.get("@type") == "Course" and node.get("description") != text:
                    node["description"] = text
                    changed += 1
    if changed:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(blocks, handle, ensure_ascii=False, indent=1)
            handle.write("\n")
    return changed


SW_PATH = os.path.join(REPO_ROOT, "sw.js")
SW_SHELL = ("/", "/courses/programming-ai-baccalaureate-2/",
            "/courses/programming-ai-baccalaureate-2/term-1/")
SW_FILES = ("/assets/fonts/Cairo-400.woff2", "/assets/fonts/Cairo-700.woff2",
            "/assets/images/fav32.png", "/assets/images/fav192.png",
            "/assets/images/fav512.png", "/manifest.webmanifest")

# مقاسات صورة الإعلان في الرئيسة كما تختارها <picture> في index.html: كلها
# محمّلة مسبقًا، فالصفحة الرئيسة تفتح بلا اتصال وصورتها معها. والـPNG
# الاحتياطي (793 ك.ب) لا يُحمَّل مسبقًا: ستة أضعاف الثلاثة، وهو لمتصفح لا
# يفهم WebP وحده، و`png` في STATIC_RE يخزّنه في أول زيارة متصلة على أي حال.
SW_AD_IMAGES = ("/assets/images/amr-abdelsalam-ad-768.webp",
                "/assets/images/amr-abdelsalam-ad-1080.webp",
                "/assets/images/amr-abdelsalam-ad-1536.webp")


def service_worker_precache():
    """قائمة القشرة وبصماتها: كل ملف بمعرّفه `?v=` كما تُخدَم الصفحات.

    الأصول هنا تحمل بصمة محتواها، فمفتاح الكاش يتغيّر مع تغيّر الملف، ولا
    يخدم عامل الخدمة نسخة قديمة بعد نشر.
    """
    urls = list(SW_SHELL)
    urls.append("/assets/css/parmaga.css?v=%s" % css_version())
    scripts = sorted(p.name for p in (Path(REPO_ROOT) / "assets" / "js").glob("*.js"))
    for name in scripts:
        stamp = script_version(name)
        urls.append("/assets/js/%s?v=%s" % (name, stamp) if stamp else "/assets/js/%s" % name)
    urls.extend(SW_FILES)
    urls.extend(SW_AD_IMAGES)
    return urls


def service_worker_build():
    """بصمة البناء: CSS وJS وsw.js نفسه وصور الإعلان، نفسها في sw.js وفي الصفحات.

    sw.js يُقرأ وقد حُلَّ محل BUILD وPRECACHE مكانهما، وإلا دارت البصمة على
    نفسها. وبلا إدخال sw.js في البصمة لا يتغيّر العنوان حين يُصلَح العامل
    وحده، فيبقى على الحافة أربع ساعات — وهي الحالة التي جاء هذا كله لها.
    وبايتات صور الإعلان داخلة لأنها محمّلة مسبقًا في قشرة البناء: تبديل
    الصورة بلا تغيير في CSS ولا JS ولا sw.js لا يغيّر البصمة، فتبقى الصورة
    القديمة في القشرة تُخدَم أبدًا. فالصورة التي تُخزَّن مسبقًا تدخل البصمة.
    """
    digest = hashlib.sha256()
    for path in [Path(REPO_ROOT) / "assets" / "css" / "parmaga.css"] + \
            sorted((Path(REPO_ROOT) / "assets" / "js").glob("*.js")) + \
            [Path(REPO_ROOT) / url.lstrip("/") for url in SW_AD_IMAGES]:
        if path.is_file():
            digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode("ascii"))
    sw = Path(SW_PATH)
    if sw.is_file():
        body = re.sub(r"var BUILD = '[^']*';", "var BUILD = '<BUILD>';", read_text(SW_PATH), count=1)
        body = re.sub(r"var PRECACHE = \[.*?\];", "var PRECACHE = <PRECACHE>;", body, count=1, flags=re.S)
        # بصمة CSS داخل CRITICAL تُحلّ إلى رمز ثابت مثل PRECACHE: القيمة تُولَّد
        # من الورقة نفسها، فحسابها داخل البصمة يجعل البصمة تعتمد على ناتجها
        # السابق. أما بقية CRITICAL فتبقى داخلة، فتغيّر عضويتها يغيّر البصمة.
        body = re.sub(r"/assets/css/parmaga\.css\?v=[0-9a-f]+",
                      "/assets/css/parmaga.css?v=<CSS>", body)
        digest.update(hashlib.sha256(body.encode("utf-8")).hexdigest().encode("ascii"))
    return digest.hexdigest()[:8]


def stamp_sw_build(html):
    """بصمة العامل في الصفحة، فيُسجَّل /sw.js?v=<build> لا عنوانًا ثابتًا.

    الصفحات لا تُخزَّن على الحافة (max-age=600 وcf-cache-status: DYNAMIC)،
    بخلاف /sw.js الذي يُخزَّن أربع ساعات. فالبصمة في الصفحة تجعل لكل نشر
    عنوان عامل جديدًا، فيُخفق الكاش على الحافة ويصل العامل الجديد في الزيارة
    التالية لا بعد أربع ساعات. و/sw.js نفسه يبقى بلا بصمة، فيستطيع عامل قديم
    مسجَّل عليه أن يحدّث نفسه ويسلّم.
    """
    return re.sub(r'data-sw-build="[0-9a-f]{8}"',
                  'data-sw-build="%s"' % service_worker_build(), html)


def stamp_critical(body, precache):
    """CRITICAL يحمل مدخل CSS نفسه الذي يحمله PRECACHE.

    قبل ذلك كان الختم يكتب BUILD وPRECACHE وحدهما، فبقي مدخل CSS في CRITICAL
    على بصمة قديمة أبدًا: التركيب يطلب الورقة مرتين بمفتاحين مختلفين، ويبقى
    مفتاح ميت في الكاش، ولا يفشل التركيب لأن المضيف يجيب 200 لأي استعلام.
    """
    css_entry = next((url for url in precache
                      if url.startswith("/assets/css/parmaga.css?v=")), None)
    if not css_entry:
        return body

    def replace(match):
        inner = re.sub(r"/assets/css/parmaga\.css\?v=[0-9a-f]+", css_entry, match.group(1))
        return "var CRITICAL = [" + inner + "];"

    return re.sub(r"var CRITICAL = \[([^\]]*)\];", replace, body, count=1, flags=re.S)


def stamp_service_worker():
    """BUILD وقائمة القشرة في sw.js من الملفات نفسها، لا من رقم مكتوب بيد."""
    if not os.path.isfile(SW_PATH):
        return None
    build = service_worker_build()
    precache = service_worker_precache()
    before = read_text(SW_PATH)
    after = re.sub(r"var BUILD = '[^']*';", "var BUILD = '%s';" % build, before, count=1)
    payload = "[" + ",\n  ".join('"%s"' % url for url in precache) + "]"
    after = re.sub(r"var PRECACHE = \[[^\]]*\];", "var PRECACHE = " + payload + ";",
                   after, count=1, flags=re.S)
    if "var PRECACHE = __PRECACHE__;" in after:
        after = after.replace("var PRECACHE = __PRECACHE__;", "var PRECACHE = " + payload + ";", 1)
    after = stamp_critical(after, precache)
    if after != before:
        safe_write(SW_PATH, after, "lf", force=True)
        return build
    return build


def sync_static_schema():
    """كتلة JSON-LD في الصفحات المكتوبة بيد تُولَّد من الملف، لا تُنسخ بيد.

    الرئيسة والشروط ليستا ناتج محرّك الدروس، فكانت كتلتهما تُحرَّر يدويًا
    وتتخلّف عن الملف كلما تغيّر — وهو ما أوقف الحارس بعد تغيير صيغة التاريخ.
    """
    synced = []
    for rel, route in _STATIC_SCHEMA_ROUTES.items():
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.isfile(path):
            continue
        tags = schema_for_path(route)
        if not tags:
            continue
        before = read_text(path)
        after = _LD_BLOCK.sub(lambda match: tags, before, count=1)
        if after != before:
            safe_write(path, after, "crlf", force=True)
            synced.append(rel)
    return synced


def stamp_static_pages():
    """يختم الصفحات المكتوبة بيد: الرئيسة والشروط وصفحة الخطأ، فلا تعود بلا بصمة."""
    stamp_service_worker()
    stamped = sync_static_schema()
    for rel in ("index.html", "terms/index.html", "404.html"):
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.isfile(path):
            continue
        before = read_text(path)
        after = stamp_versions(before)
        if after != before:
            safe_write(path, after, "crlf", force=True)
            stamped.append(rel)
    return stamped


def schema_blocks():
    """كتل JSON-LD لكل مسار، كما وردت منقّاة ومتحقَّقًا منها في المواصفة."""
    with open(SCHEMA_BLOCKS_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def schema_for_path(path):
    """وسوم <script type="application/ld+json"> لمسار واحد، أو فراغ."""
    blocks = schema_blocks().get(path)
    if not blocks:
        return ""
    tags = []
    for block in blocks:
        payload = json.dumps(block, ensure_ascii=False, indent=1)
        # </script> داخل البيانات ينهي الوسم مبكرًا؛ لا يقع اليوم، ويُحرس.
        payload = payload.replace("</", "<\\/")
        tags.append('<script type="application/ld+json">\n%s\n</script>' % payload)
    return "\r\n".join(tags)


def lesson_trail_html_for(path):
    """فتات المسار تحت وصف الدرس، بالمكوّن نفسه الذي تحمله صفحات الوحدة والترم.

    لا سطر جديد ولا نمط جديد: `hub-crumb` و`_crumb` نفسهما، فتُقرأ الصفحات
    الثلاث صفحةً واحدة. والمستويات: الرئيسية › المنهج › الترم › الوحدة › الدرس.
    """
    for entry in published_lesson_catalog(REPO_ROOT):
        if entry["href"] == path:
            return ('<nav class="hub-crumb" aria-label="مسار التصفح">\r\n<ol>\r\n%s\r\n</ol>\r\n</nav>'
                    % _crumb(lesson_trail(entry)))
    return ""


def build_lesson_lede(config, subject, has_audio):
    """السطر تحت h1: مكان الدرس، ثم سؤاله، ثم ما تحمله كل صفحة."""
    tail = "\u060C مع تسجيل صوتي" if has_audio else ""
    return (
        "%s\u060C منهج البرمجة والذكاء الاصطناعي \u2014 الصف الثاني الثانوي\u060C البكالوريا. "
        "يجيب الدرس عن سؤال: %s %d صفحة\u060C لكل صفحة نصها الكامل بالعربية والإنجليزية%s\u060C "
        "وإمكانية تحميله كملف pdf {{PDFLINK}}."
        % (subject, config["pivotQuestionAr"], config["declaredPageCount"], tail))



SECURITY_FLAG_KEYS = tuple(
    flag_key for flag_key, _desc, _pat in verify_lesson.SECURITY_CHECKS
) + ("findings",)


def local_tag(tag):
    return tag.split("}")[-1] if "}" in tag else tag


def read_text(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def load_config(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_manifest(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def svg_dir_for(config):
    return os.path.join(
        REPO_ROOT, "assets", "lessons",
        config["course"], config["term"], config["chapter"], config["lesson"],
    )


def manifest_relpath_for(config):
    return os.path.join(
        "docs", "content", "manifests",
        config["course"], config["term"], config["chapter"],
        config["lesson"] + ".json",
    )


def context_relpath_for(config):
    return os.path.join(
        "docs", "content", "context",
        config["course"], config["term"], config["chapter"],
        config["lesson"] + ".md",
    )


def lesson_html_relpath_for(config):
    return os.path.join(
        "courses",
        config["course"], config["term"], config["chapter"], config["lesson"],
        "index.html",
    )


def scan_svg(svg_abs_path):
    with open(svg_abs_path, "rb") as f:
        raw = f.read()
    # بوابة التطبيع: صفحة SVG لم تُطبَّع تُرسم معكوسة الأسطر على WebKit/iOS.
    # النشر يقيس ما في القرص، فالصفحة غير المطبَّعة تفشل بصوت عالٍ بدل أن تُنشر.
    # التطبيع فعل صريح: tools/normalize_rtl_svg.py.
    text = raw.decode("utf-8")
    if normalize_rtl_svg.normalize(text) != text:
        raise SystemExit(
            "un-normalised RTL page SVG: %s\n"
            "run: python3 tools/normalize_rtl_svg.py --stdout %s > /tmp/p.svg && mv /tmp/p.svg %s"
            % (svg_abs_path, svg_abs_path, svg_abs_path)
        )
    sha = hashlib.sha256(raw).hexdigest()
    n_bytes = len(raw)
    root = ET.fromstring(raw)
    text_count = sum(1 for e in root.iter() if local_tag(e.tag) == "text")
    fonts = set()
    for e in root.iter():
        for a, v in e.attrib.items():
            if local_tag(a) == "font-family":
                for part in v.split(","):
                    name = part.strip().strip("'\"")
                    if name:
                        fonts.add(name)
    width = root.get("width") or ""
    height = root.get("height") or ""
    view_box = root.get("viewBox") or ""
    text = raw.decode("utf-8")
    detected = verify_lesson.scan_security(text)
    detected_keys = {k for k, _ in detected}
    security = {}
    for flag_key in SECURITY_FLAG_KEYS:
        if flag_key == "findings":
            security["findings"] = []
        else:
            security[flag_key] = flag_key in detected_keys
    return {
        "sha256": sha,
        "bytes": n_bytes,
        "width": width,
        "height": height,
        "viewBox": view_box,
        "textElementCount": text_count,
        "fontsReferenced": sorted(fonts),
        "security": security,
    }


def build_manifest(config):
    svg_dir = svg_dir_for(config)
    pages = []
    for idx, page in enumerate(config["pages"], start=1):
        svg_file = page["id"] + ".svg"
        measured = scan_svg(os.path.join(svg_dir, svg_file))
        pages.append({
            "id": page["id"],
            "file": svg_file,
            "sourceFileName": svg_file,
            "order": idx,
            "role": page["role"],
            "sha256": measured["sha256"],
            "bytes": measured["bytes"],
            "width": measured["width"],
            "height": measured["height"],
            "viewBox": measured["viewBox"],
            "encoding": "utf-8",
            "xmlWellFormed": True,
            "textElementCount": measured["textElementCount"],
            "fontsReferenced": measured["fontsReferenced"],
            "security": measured["security"],
            "descriptionAr": page["descriptionAr"],
        })
    return {
        "schemaVersion": 2,
        "course": config["course"],
        "term": config["term"],
        "chapter": config["chapter"],
        "lesson": config["lesson"],
        "displayTitleAr": config["displayTitleAr"],
        "displayTitleEn": config["displayTitleEn"],
        "permanentPath": "/courses/{0}/{1}/{2}/{3}/".format(
            config["course"], config["term"], config["chapter"], config["lesson"]),
        "assetBasePath": "/assets/lessons/{0}/{1}/{2}/{3}/".format(
            config["course"], config["term"], config["chapter"], config["lesson"]),
        "status": config["status"],
        "inventoryDate": config["inventoryDate"],
        "checksumAlgorithm": "sha256",
        "declaredPageCount": config["declaredPageCount"],
        "custodyRepository": config["custodyRepository"],
        "custodySnapshot": config["custodySnapshot"],
        "notes": list(config["extraNotes"]),
        "pages": pages,
    }


def dumps_canonical(value, indent=2, max_width=300):
    """Column-aware canonical JSON writer."""
    def primitive_repr(v):
        if v is None:
            return "null"
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return json.dumps(v)
        if isinstance(v, str):
            return json.dumps(v, ensure_ascii=False)
        raise TypeError(type(v))

    def encode(v, level, col):
        pad = " " * (indent * level)
        pad_inner = " " * (indent * (level + 1))
        if v is None or isinstance(v, (bool, int, float, str)):
            return primitive_repr(v)
        if isinstance(v, list):
            if not v:
                return "[]"
            if all(not isinstance(e, (list, dict)) for e in v):
                flat = "[" + ", ".join(primitive_repr(e) for e in v) + "]"
                if col + len(flat) <= max_width:
                    return flat
            items = [pad_inner + encode(e, level + 1, indent * (level + 1)) for e in v]
            return "[\n" + ",\n".join(items) + "\n" + pad + "]"
        if isinstance(v, dict):
            if not v:
                return "{}"
            items = []
            for k, val in v.items():
                key_str = json.dumps(k, ensure_ascii=False)
                prefix = pad_inner + key_str + ": "
                val_str = encode(val, level + 1, len(prefix))
                items.append(prefix + val_str)
            return "{\n" + ",\n".join(items) + "\n" + pad + "}"
        raise TypeError(type(v))

    return encode(value, 0, 0)


def manifest_to_text(manifest):
    return dumps_canonical(manifest) + "\n"


# الرقم الذي ينعكس في نص عربي: رقم-شرطة-رقم، ورقم-نسبة. العزل في <bdi> يثبّت
# ترتيبه، ولا يضيف حرفًا إلى النص فيبقى النسخ واللصق كما هو. لا يُطبَّق على
# النص الإنجليزي: ترتيبه سليم أصلًا.
_REVERSING_NUMBER = re.compile(r"\d+(?:-\d+)+|\d+%")


def isolate_rtl_numbers(text):
    """يهرّب النص ويحيط كل رقم ينعكس بـ<bdi>، بلا تغيير حرف واحد من النص."""
    out = []
    last = 0
    for match in _REVERSING_NUMBER.finditer(text):
        out.append(html_escape(text[last:match.start()], quote=True))
        out.append("<bdi>%s</bdi>" % html_escape(match.group(0), quote=True))
        last = match.end()
    out.append(html_escape(text[last:], quote=True))
    return "".join(out)


def heading_count(transcript, page):
    """كم سطرًا في أول النص عنوانٌ لا متن.

    صفحة الغلاف كلها عنوان: اسم الوحدة، وعنوان الدرس، ثم مقابلهما الإنجليزي.
    وفي بقية الصفحات عنوان عربي واحد ومقابله الإنجليزي إن وُجد، ويبدأ المتن
    حين يتكرر تسلسل اللغتين (عربي ثم إنجليزي) مرة ثانية.
    """
    if not transcript:
        return 0
    if page.get("role") == "opening":
        return len(transcript)
    if len(transcript) >= 3 and transcript[2]["lang"] == transcript[0]["lang"]:
        return 2 if transcript[1]["lang"] != transcript[0]["lang"] else 1
    return len(transcript) if len(transcript) <= 2 else 2


# عناوين الأقسام من عناوين الشرائح نفسها: ترقية بنية فقط، بلا كلمة جديدة.
# العنوان يُضاف h2 مخفيًّا بأداة الموقع القائمة (.viewer-sr)، فيبقى الشكل
# المرئي بايتًا بايتًا كما هو، ويبقى h3 داخل النص على حاله لأن اللاعب
# والمشغّل يعتمدان عليه. درس واحد في كل مرة، فالتراجع سطر واحد.
SECTION_HEADING_LESSONS = {
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-04",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-04",
}


# الدروس التي يُعرض نصها العربي مفتوحًا افتراضيًّا، والإنجليزي داخل طيّ متداخل.
# القياس الذي جاء بها: نص 4-1 و4-4 عربيُّه 46.9% و43.3%، وإنجليزيُّه 53.1%
# و56.7%؛ فتح الكل يضاعف الطول ويقطع إيقاع القراءة العربية. درس واحد في كل
# مرة، فإخراج درس من هذه المجموعة يعيده إلى حاله السابقة بلا أثر آخر.
VISIBLE_TRANSCRIPT_LESSONS = {
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-01/lesson-04",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-02/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-03/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-01",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-02",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-03",
    "programming-ai-baccalaureate-2/term-1/chapter-04/lesson-04",
}


def _transcript_line(item, tag):
    body = (isolate_rtl_numbers(item["text"]) if item["dir"] == "rtl"
            else html_escape(item["text"], quote=True))
    return '<%s lang="%s" dir="%s">%s</%s>' % (tag, item["lang"], item["dir"], body, tag)


def render_page_block(page, transcript, total, is_first, config):
    n = page["order"]
    page_id = page["id"]
    html_id = "page-{}".format(n)
    alt = html_escape(page["descriptionAr"], quote=True)
    lazy = "" if is_first else ' loading="lazy"'
    # صفحة الغلاف هي عنصر LCP: تُطلب بأولوية عالية بدل أن تُكتشف متأخرة.
    priority = ' fetchpriority="high"' if is_first else ""
    src = "/assets/lessons/%s/%s/%s/%s/%s.svg" % (
        config["course"], config["term"], config["chapter"], config["lesson"], page_id)
    lines = [
        '<li class="lesson-page" id="%s" data-page-index="%d">' % (html_id, n),
    ]
    lesson_key = "%s/%s/%s/%s" % (config["course"], config["term"],
                                  config["chapter"], config["lesson"])
    visible = lesson_key in VISIBLE_TRANSCRIPT_LESSONS
    lines += [
        '<h2 role="presentation">الصفحة %d من %d</h2>' % (n, total),
        '<img class="lesson-page-image" data-page-image src="%s" width="%s" height="%s"%s%s alt="%s">'
            % (src, page["width"], page["height"], lazy, priority, alt),
        # `open` لا CSS: النص يبقى داخل .lesson-transcript، فيبقى عقد الطباعة
        # (ADR-0011) كما هو: الترانسكربت مستبعد في الطباعة بحكم الصنف نفسه.
        '<details class="lesson-transcript" open>' if visible else '<details class="lesson-transcript">',
        "<summary>نص الصفحة %d</summary>" % n,
        '<div class="transcript-body">',
    ]
    # عنوان الصفحة في أول النص: العربي ثم مقابله الإنجليزي، ويبدأ المتن بعدهما.
    # هما عنوانا الصفحة الحقيقيان، فيصيران h3 داخل مخطط العناوين بعد أن خرج
    # العدّاد منه. التنسيق يُعاد إلى تنسيق الفقرة في الورقة، فلا يتغيّر الشكل.
    headings = heading_count(transcript, page)
    promote = lesson_key in SECTION_HEADING_LESSONS
    promoted = False

    def tag_for(index):
        """نفس تصنيف السطور الذي كان قبل التجميع: أول headings سطرًا عنوان."""
        nonlocal promoted
        tag = "h3" if index < headings else "p"
        if promote and not promoted and tag == "h3" and transcript[index]["lang"] == "ar":
            tag = "h2"
            promoted = True
        return tag

    if visible:
        # العربي أولًا وظاهرًا، ثم الإنجليزي في طيّ متداخل باسمه. الترتيب داخل
        # كل لغة محفوظ كما في الإعداد، والتصنيف عنوان/متن محسوب على الترتيب
        # الأصلي نفسه، فلا يتغيّر ما يُعدّ عنوانًا.
        for index, item in enumerate(transcript):
            if item["lang"] == "ar":
                lines.append(_transcript_line(item, tag_for(index)))
        # لا يُخرج طيّ إنجليزي فارغ: شريحة عربية بلا مقابل إنجليزي تبقى
        # بعربيها وحده، فلا يظهر صندوق «النص الإنجليزي» بلا نص تحته.
        if any(item["lang"] != "ar" for item in transcript):
            lines.append('<details class="lesson-transcript">')
            lines.append("<summary>النص الإنجليزي</summary>")
            lines.append('<div class="transcript-body">')
            for index, item in enumerate(transcript):
                if item["lang"] != "ar":
                    lines.append(_transcript_line(item, tag_for(index)))
            lines.append("</div>")
            lines.append("</details>")
    else:
        for index, item in enumerate(transcript):
            lines.append(_transcript_line(item, tag_for(index)))
    lines.append("</div>")
    lines.append("</details>")
    lines.append("</li>")
    return "\n".join(lines)


_PUBLISHED_LESSON_ROUTE = re.compile(
    r"/courses/programming-ai-baccalaureate-2/term-1/"
    r"chapter-(0[1-4])/lesson-(0[1-9]|[1-9][0-9])/"
)


class _PublishedLessonLinks(HTMLParser):
    """Collect only the anchors inside the unique #lessons section."""

    def __init__(self):
        super().__init__()
        self.sections = []
        self.count = 0
        self.hrefs = []
        self.bar = 0
        self.heading = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            selected = attrs.get("id") == "lessons"
            self.sections.append(selected)
            self.count += int(selected)
        # شريط «المنهج كامل» صار داخل #lessons، ورابطه مسار كورس لا درس،
        # فجمعه مع الدروس يوقف الأداة بلا سبب. يُستثنى الشريط وحده.
        elif tag == "p" and "home-course-link" in (attrs.get("class") or "") and any(self.sections):
            self.bar += 1
        elif tag == "h3" and any(self.sections):
            self.heading += 1
        elif tag == "a" and any(self.sections) and not self.bar and not self.heading:
            self.hrefs.append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag == "section" and self.sections:
            self.sections.pop()
        elif tag == "p" and self.bar:
            self.bar -= 1
        elif tag == "h3" and self.heading:
            self.heading -= 1


def published_lesson_paths(root):
    root = Path(root).resolve()
    parser = _PublishedLessonLinks()
    parser.feed(read_text(root / "index.html"))
    parser.close()
    if parser.count != 1 or any(parser.sections):
        raise ValueError("expected one closed #lessons section")

    seen = set()
    previous = None
    for href in parser.hrefs:
        match = _PUBLISHED_LESSON_ROUTE.fullmatch(href or "")
        if match is None:
            raise ValueError("invalid published lesson destination: %r" % href)
        if href in seen:
            raise ValueError("duplicate published lesson destination: %s" % href)
        order = tuple(map(int, match.groups()))
        if previous is not None and order <= previous:
            raise ValueError("published lesson order conflicts with curriculum: %s" % href)
        page = root / (href[1:] + "index.html")
        if not page.is_file() or root not in page.resolve().parents:
            raise ValueError("missing or out-of-repository published lesson: %s" % href)
        seen.add(href)
        previous = order
    return tuple(parser.hrefs)


ARABIC_LESSON_ORDINALS = (
    "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع",
)
ARABIC_LESSON_LINK = (
    "الحادي", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع",
)
ARABIC_LESSON_TENS = {
    20: "العشرون", 30: "الثلاثون", 40: "الأربعون", 50: "الخمسون",
    60: "الستون", 70: "السبعون", 80: "الثمانون", 90: "التسعون",
}
def arabic_ordinal(number):
    """الترتيب مكتوبًا: 1 ← الأول، 10 ← العاشر، 11 ← الحادي عشر، 21 ← الحادي والعشرون."""
    number = int(number)
    if number < 1:
        raise ValueError("ordinal out of range: %r" % (number,))
    if number <= 9:
        return ARABIC_LESSON_ORDINALS[number - 1]
    if number == 10:
        return "العاشر"
    if number < 20:
        return ARABIC_LESSON_LINK[number - 11] + " عشر"
    tens = (number // 10) * 10
    unit = number % 10
    if tens not in ARABIC_LESSON_TENS:
        raise ValueError("ordinal out of range: %r" % (number,))
    return (ARABIC_LESSON_LINK[unit - 1] + " و" + ARABIC_LESSON_TENS[tens]) if unit else ARABIC_LESSON_TENS[tens]


class _HubLessonCards(HTMLParser):
    """عناوين الدروس ووحداتها كما كُتبت في الرئيسة: مصدر واحد للشريط.

    الترتيب والتحقق من `published_lesson_paths`، وهذه الفئة تقرأ ما يخصّ
    القارئ وحده: اسم الوحدة، واسم الترم، وعنوان الدرس المخفي في البطاقة.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cards = {}
        self._term = ""
        self._unit = ""
        self._h3 = None
        self._unit_text = None
        self._title_text = None
        self._href = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        if tag == "h3":
            self._h3 = []
        elif tag == "span" and "home-unit-label" in classes:
            self._unit_text = []
        elif tag == "span" and "home-lesson-sr-title" in classes:
            self._title_text = []
        elif tag == "a" and (attributes.get("href") or "").startswith("/courses/"):
            self._href = attributes["href"]

    def handle_endtag(self, tag):
        if tag == "h3" and self._h3 is not None:
            text = "".join(self._h3).strip()
            if text:
                self._term = text
            self._h3 = None
        elif tag == "span" and self._unit_text is not None:
            self._unit = "".join(self._unit_text).strip().rstrip(":").strip()
            self._unit_text = None
        elif tag == "span" and self._title_text is not None:
            title = "".join(self._title_text).strip()
            if title.endswith("."):
                title = title[:-1].strip()
            if self._href and title:
                self.cards.setdefault(self._href, {
                    "term": self._term,
                    "unit": self._unit,
                    "title": title,
                })
            self._title_text = None
        elif tag == "a":
            self._href = None

    def handle_data(self, data):
        if self._h3 is not None:
            self._h3.append(data)
        if self._unit_text is not None:
            self._unit_text.append(data)
        if self._title_text is not None:
            self._title_text.append(data)


def published_lesson_catalog(root):
    """كل درس منشور بترتيبه: عنوانه القانوني، وعنوانه، وترمه ووحدته.

    الترتيب من `published_lesson_paths` (وهي تتحقق من الصلاحية والترتيب)،
    والأسماء من بطاقات الرئيسة نفسها، فلا يُخترع عنوان ولا وحدة، ولا يعتمد
    الشريط على قراءة الإعدادات.
    """
    root = Path(root).resolve()
    published = published_lesson_paths(root)
    parser = _HubLessonCards()
    parser.feed(read_text(root / "index.html"))
    parser.close()
    catalog = []
    units = []
    for href in published:
        card = parser.cards.get(href)
        if card is None:
            # بطاقة بلا عنوان: لا يُدّعى باسم في الشريط.
            continue
        unit_key = (card["term"], card["unit"])
        if unit_key not in units:
            units.append(unit_key)
        catalog.append({
            "href": href,
            "term": card["term"],
            "unit": card["unit"],
            "unit_number": units.index(unit_key) + 1,
            "lesson_number": sum(1 for entry in catalog if (entry["term"], entry["unit"]) == unit_key) + 1,
            "title": card["title"],
        })
    return catalog


def lesson_unit_for(path, root):
    """«الوحدة الثانية» لمسار درس، من بطاقات الرئيسة."""
    for entry in published_lesson_catalog(root):
        if entry["href"] == path:
            return entry["unit"]
    return ""


def lesson_ordinal_for(path, root):
    """«الدرس الثاني» لمسار درس، من ترتيبه داخل وحدته في المنشور."""
    for entry in published_lesson_catalog(root):
        if entry["href"] == path:
            return "الدرس " + arabic_ordinal(entry["lesson_number"])
    return ""


def lesson_trail(current):
    """(الاسم, المسار) لمستويات مسار الدرس، من الجذر إلى الدرس نفسه.

    الأسماء من فتات الموقع نفسه (hub-crumb) لا من مخترَع جديد: الرئيسية،
    المنهج، ثم اسم الترم كما يُعرض، ثم الوحدة، ثم الدرس برقمه الترتيبي.
    """
    if current is None:
        return []
    parts = current["href"].strip("/").split("/")
    course = "/%s/%s/" % (parts[0], parts[1])
    term = course + parts[2] + "/"
    unit = term + parts[3] + "/"
    return [
        ("الرئيسية", "/"),
        ("المنهج", course),
        (current["term"], term),
        (current["unit"], unit),
        ("الدرس " + arabic_ordinal(current["lesson_number"]), None),
    ]


def lesson_trail_html(current, catalog=None, css_class="lesson-picker-note"):
    """صفّ المسار داخل لوحة الدروس، بمكوّنات اللوحة نفسها لا بمكوّن جديد."""
    trail = lesson_trail(current)
    if not trail:
        return ""
    cells = []
    for index, (name, href) in enumerate(trail):
        if index:
            cells.append('<span aria-hidden="true">&#8249;</span>')
        if href is None:
            cells.append('<span aria-current="page">%s</span>' % html_escape(name))
        else:
            cells.append('<a class="lesson-picker-unit-link" href="%s">%s</a>'
                         % (html_escape(href, quote=True), html_escape(name)))
    return ('<nav class="%s" aria-label="مسار الصفحة">%s</nav>'
            % (css_class, " ".join(cells)))


def build_lesson_strip(path, root):
    """الشريط أعلى الدرس: وحدة ودرس في الوسط، سهم لكل اتجاه، وقائمة الدروس.

    الروابط كلها <a href> حقيقية تعمل بلا JavaScript؛ الملف المضاف يفتح اللوحة
    وحدها. لا أرقام في الواجهة: الترتيب مكتوب كلمات.
    """
    catalog = published_lesson_catalog(root)
    index = next((i for i, entry in enumerate(catalog) if entry["href"] == path), None)
    # درس غير منشور بعد (توليد لمعاينة أو اختبار): الشريط يُبنى بلا سهمين وبلا
    # ادّعاء وحدة أو ترم، فلا يظهر شيء غير صحيح على صفحة.
    current = catalog[index] if index is not None else None

    def step(entry, relation, arrow):
        if entry is None:
            # الدرس الأول: السهم الخلفي ليس زرًا ميتًا بل طريق إلى الرئيسة،
            # رابط حقيقي rel="up" يتبعه الزاحف ويخرج به القارئ من أعلى الدرس.
            if relation == "prev":
                return (
                    '<a class="lesson-switch-step" rel="up" data-lesson-up href="/" '
                    'aria-label="الصفحة الرئيسية"><span aria-hidden="true" dir="ltr">%s</span></a>'
                    % arrow
                )
            return (
                '<span class="lesson-switch-step" aria-hidden="true" data-lesson-%s>'
                '<span dir="ltr">%s</span></span>' % (relation, arrow)
            )
        # نص الرابط يقول إلى أين يذهب: عنوان الدرس المجاور في span مخفي بصريًا
        # بالصنف viewer-sr نفسه المستخدم في صفحة الدرس، فلا CSS جديد. الاسم الذي
        # كان في aria-label انتقل إلى النص نفسه، والسهم يبقى aria-hidden.
        label = ("الدرس السابق: " if relation == "prev" else "الدرس التالي: ") + entry["title"]
        return (
            '<a class="lesson-switch-step" rel="%s" data-lesson-%s href="%s">'
            '<span class="viewer-sr">%s</span>'
            '<span aria-hidden="true" dir="ltr">%s</span></a>'
            % (
                relation,
                relation,
                html_escape(entry["href"], quote=True),
                html_escape(label),
                arrow,
            )
        )

    if current is None:
        here_label = "الدروس"
        note = None
    else:
        here_label = current["unit"] + " ـ " + "الدرس " + arabic_ordinal(current["lesson_number"])
        note = current["term"]

    rows = []
    last_unit = None
    for entry in catalog:
        is_current = current is not None and entry["href"] == current["href"]
        # عنوان الوحدة قبل أول درس فيها: بأربع وحدات لا يكفي «الدرس الأول» وحده،
        # فالسطر يقول أي وحدة ثم أي درس داخلها.
        if entry["unit"] != last_unit:
            last_unit = entry["unit"]
            rows.append(
                '<li class="lesson-picker-unit" role="presentation">'
                '<a class="lesson-picker-unit-link" href="%s">%s</a></li>'
                % (html_escape(re.sub(r"lesson-\d+/$", "", entry["href"]), quote=True),
                   html_escape(entry["unit"]))
            )
        rows.append(
            '<li class="lesson-picker-item" data-lesson-id="%s"%s>'
            '<a class="lesson-picker-link" href="%s">'
            '<span class="lesson-picker-head">'
            '<span class="lesson-picker-code">الدرس %s</span>'
            '<span class="lesson-picker-title">%s</span>'
            "</span></a></li>"
            % (
                html_escape(entry["href"], quote=True),
                ' aria-current="page"' if is_current else "",
                html_escape(entry["href"], quote=True),
                arabic_ordinal(entry["lesson_number"]),
                html_escape(entry["title"]),
            )
        )

    parts = [
        '<nav class="lesson-switch" data-lesson-switch aria-label="التنقل بين الدروس">',
        step(catalog[index - 1] if index else None, "prev", "&#8594;"),
        '<button type="button" class="lesson-switch-open" data-lesson-picker '
        'aria-haspopup="dialog" aria-expanded="false" aria-controls="lesson-picker" '
        'aria-label="الدروس">',
        '<span class="lesson-switch-code" data-lesson-here>%s</span>' % html_escape(here_label),
        '<span class="lesson-switch-caret" aria-hidden="true">&#9662;</span>',
        "</button>",
        step(catalog[index + 1] if index is not None and index + 1 < len(catalog) else None, "next", "&#8592;"),
        "</nav>",
        '<dialog class="viewer-sheet lesson-picker" id="lesson-picker" '
        'data-lesson-picker-dialog aria-label="الدروس">',
        '<div class="viewer-sheet-head">',
        '<p class="viewer-sheet-title">الدروس</p>',
        '<button type="button" class="viewer-sheet-close" data-lesson-picker-close '
        'aria-label="إغلاق">&#10005;</button>',
        "</div>",
    ]
    if note is not None:
        parts.append('<p class="lesson-picker-note">%s</p>' % note)
    parts.extend([
        '<ol class="lesson-picker-list" data-lesson-list role="list">',
        "\n".join(rows),
        "</ol>",
        # التذييل أُزيل من الصفحة، فالرابط إلى الرئيسة يعيش في اللوحة: وسم حقيقي
        # يعمل بلا سكربت ويتبعه الزاحف، وفي مكان لا يزاحم عنوان اللوحة.
        '<p class="lesson-picker-home-row"><a class="lesson-picker-home" href="/">الرجوع إلى الصفحة الرئيسية</a></p>',
        "</dialog>",
    ])
    return "\n".join(parts)


VIDEOS_PATH = os.path.join(TOOLS_DIR, "lesson_videos.json")


def lesson_videos():
    """بيانات الفيديو من ملف واحد: معرّف كل درس، وعنوانه، وتاريخ نشره، وملصقه.

    لا شيء هنا مخترع: العنوان من oEmbed، وتاريخ النشر من تغذية قائمة يوتيوب
    نفسها، والملصق نسخة محلية من صورة الفيديو بمقاس 1280×720. وما ليس في
    الملف لا يُكتب في الصفحة.
    """
    if not os.path.isfile(VIDEOS_PATH):
        return {"lessons": {}, "units": {}}
    with open(VIDEOS_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def lesson_video_entry(config):
    return lesson_videos().get("lessons", {}).get(
        "%s/%s" % (config["chapter"], config["lesson"]))


def lesson_video_html(config):
    """واجهة الفيديو: ملصق محلي وزر تشغيل، ولا iframe ولا سكربت يوتيوب قبل الضغط.

    الصورة تُحمَّل بكسلها المحلي وحده، والضغطة وحدها هي التي تُنشئ الإطار
    (السكربت المضمَّن في القالب). فالصفحة لا تطلب من يوتيوب شيئًا في التحميل
    الأول، ولا يعرف الزائر أن الفيديو مستضاف هناك قبل أن يطلبه بنفسه.
    """
    entry = lesson_video_entry(config)
    if not entry:
        return ""
    video_id = entry["videoId"]
    title = entry.get("title") or ("فيديو الدرس " + config["displayNumber"])
    poster = "/" + entry["poster"].lstrip("/")
    parts = [
        '<section class="lesson-video" data-lesson-video '
        'aria-labelledby="lesson-video-title">',
        '<h2 class="lesson-video-title" id="lesson-video-title">فيديو الدرس</h2>',
        '<button type="button" class="lesson-video-facade" data-video-play '
        'data-video-id="%s" data-video-title="%s">'
        % (html_escape(video_id, quote=True), html_escape(title, quote=True)),
        '<img class="lesson-video-poster" data-src="%s" width="%d" height="%d" alt="" '
        'decoding="async">'
        % (html_escape(poster, quote=True), entry.get("posterWidth", 1280),
           entry.get("posterHeight", 720)),
        '<span class="lesson-video-cta">'
        '<span class="lesson-video-icon" aria-hidden="true">▶</span>'
        '<span class="lesson-video-label">تشغيل الفيديو</span>'
        '</span>',
        '</button>',
        '</section>',
    ]
    return "\n".join(parts)


ARABIC_ORDINALS = {1: "الأول", 2: "الثاني", 3: "الثالث", 4: "الرابع", 5: "الخامس",
                   6: "السادس", 7: "السابع", 8: "الثامن", 9: "التاسع", 10: "العاشر"}
ARABIC_ORDINALS_F = {1: "الأولى", 2: "الثانية", 3: "الثالثة", 4: "الرابعة",
                     5: "الخامسة", 6: "السادسة", 7: "السابعة", 8: "الثامنة"}


def lesson_pdf_link_html(config):
    """كلمتا «من هنا» داخل الوصف نفسه: هما رابط تنزيل الدرس PDF.

    الطالب يبحث عن «pdf» كثيرًا، والملف مولَّد من الصفحة نفسها بورقة الطباعة.
    فلا زر ولا سطر شرح ولا علامة: الكلمتان في آخر الوصف، بالأحمر على الشاشة.
    """
    href = "/assets/pdf/%s-%s.pdf" % (config["chapter"], config["lesson"])
    return ('<a class="lesson-pdf-link" href="%s" download="%s">من هنا</a>'
            % (html_escape(href, quote=True),
               html_escape(lesson_pdf_download_name(config), quote=True)))


def lesson_pdf_download_name(config):
    """اسم الملف عند التنزيل: رقم الدرس وعنوانه، لا اسم المجلد والملف.

    كروم يأخذ اسم الملف من آخر جزء في المسار، فيصل الطالب ملفٌّ اسمه
    chapter-01-lesson-04.pdf لا يدل على درسه. والاسم هنا من رقم الدرس وعنوانه.
    """
    try:
        unit = ARABIC_ORDINALS_F[int(str(config.get("chapter", "")).split("-")[-1])]
        lesson = ARABIC_ORDINALS[int(str(config.get("lesson", "")).split("-")[-1])]
    except (KeyError, ValueError):
        unit = lesson = ""
    prefix = "الدرس %s من الوحدة %s " % (lesson, unit) if unit and lesson else ""
    name = "%s%s | parmaga" % (prefix, config["displayTitleAr"])
    for bad in ('/', '\\', ':', '*', '?', '"', '<', '>'):
        name = name.replace(bad, " ")
    return " ".join(name.split()) + ".pdf"


def build_html(config, manifest):
    tmpl = read_text(os.path.join(TOOLS_DIR, "templates", "lesson-page.html.tmpl"))
    tmpl = tmpl.replace("\r\n", "\n")
    path = "/" + lesson_html_relpath_for(config).replace(os.sep, "/").removesuffix("index.html")
    tmpl = tmpl.replace("{{LESSON_STRIP}}", build_lesson_strip(path, REPO_ROOT))
    # سطر الترويسة ليس جزءًا من الصفحة: قرار المالك بإزالته، فلا يُنقل
    # PORT-LIST 6. اسم المادة والصف يبقيان في العنوان والوصف (البند 1).
    ordinal = lesson_ordinal_for(path, REPO_ROOT) or ("الدرس " + config["displayNumber"])
    tmpl = tmpl.replace("{{LESSON_ID}}", html_escape(path, quote=True))
    # مقاطع الشرح تُقرأ بمسار مطلق: صفحة الدرس تعيش تحت /courses/...، فالمسار
    # النسبي إليها لا يصل إلى /audio. ولا يُعلن المسار إلا إذا كان للدرس شرح
    # مسجل فعلًا (مجلد ومَنِفست)، فلا تطلب الصفحة ملفًا غير موجود ولا يظهر شريط
    # فارغ على درس بلا شرح.
    # مقاطع الشرح تعيش مع أصول الدرس نفسها، فالمسار يبقى تحت /assets/ ولا
    # يخرج إلى جذر الموقع. ولا يُعلن المسار إلا إذا كان للدرس شرح مسجّل.
    lesson_rel = path.strip("/")
    if lesson_rel.startswith("courses/"):
        lesson_rel = lesson_rel[len("courses/"):]
    audio_dir = Path(REPO_ROOT) / "assets" / "lessons" / lesson_rel / "audio"
    audio_base = ("/assets/lessons/" + lesson_rel + "/audio/") if (audio_dir / "manifest.json").is_file() else ""
    tmpl = tmpl.replace("{{AUDIO_BASE}}", html_escape(audio_base, quote=True))
    tmpl = tmpl.replace("{{AUDIO_VERSION}}", audio_version(config) if audio_base else "")
    # ورقة الأنماط تُخزَّن أربع ساعات والصفحة عشر دقائق، فبلا بصمة يعود قارئ
    # إلى صفحة جديدة بأنماط قديمة. البصمة تتغيّر وحدها مع كل تعديل للورقة.
    css_path = Path(REPO_ROOT) / "assets" / "css" / "parmaga.css"
    css_version = hashlib.sha256(css_path.read_bytes()).hexdigest()[:8] if css_path.is_file() else ""
    tmpl = tmpl.replace("{{CSS_VERSION}}", css_version)
    tmpl = tmpl.replace("{{ACADEMIC_YEAR}}", ACADEMIC_YEAR)
    tmpl = stamp_versions(tmpl, css_version)
    # «الدرس الأول» وحده يتكرّر في أربع وحدات، فالوصف يقول الوحدة أيضًا.
    unit = lesson_unit_for(path, REPO_ROOT)
    subject = ("%s من %s" % (ordinal, unit)) if unit else ordinal
    # اسم المادة والصف من الإعداد نفسه لا من نصّ مكتوب هنا: courseLabelAr هو
    # «البرمجة والذكاء الاصطناعي، ثانية بكالوريا»، ومنه يُشتق عنوان الصف وحده.
    course_label = config.get("courseLabelAr") or ""
    grade_label = course_label.split("\u060C")[-1].strip() if course_label else ""
    meta_description = lesson_meta_description(config, grade_label)
    assert_academic_year()
    lede = html_escape(build_lesson_lede(config, subject, bool(audio_base)), quote=True)
    lede = lede.replace("{{PDFLINK}}", lesson_pdf_link_html(config))
    tmpl = tmpl.replace("{{LESSON_LEDE}}", lede)
    # المسار مرئيٌّ تحت وصف الدرس، بمقياس الصفحة نفسه ولون النص الثانوي،
    # فيُقرأ مسارًا لا عنوانًا. والعنصر الأخير نصٌّ لا رابط.
    tmpl = tmpl.replace("{{LESSON_TRAIL}}", lesson_trail_html_for(path))
    tmpl = tmpl.replace("{{LESSON_VIDEO}}", lesson_video_html(config))
    permanent_url = "https://parmaga.com/courses/%s/%s/%s/%s/" % (
        config["course"], config["term"], config["chapter"], config["lesson"])
    blocks = []
    for i, page in enumerate(manifest["pages"]):
        transcript = config["pages"][i]["transcript"]
        blocks.append(render_page_block(
            page, transcript, config["declaredPageCount"], page["order"] == 1, config))
    pages_list = "\n\n".join(blocks)
    html = tmpl
    html = html.replace("{{DISPLAY_TITLE_AR}}", html_escape(config["displayTitleAr"], quote=True))
    # العنوان: اسم الدرس، ثم الصف من الإعداد إن وُجد، ثم اسم الموقع.
    page_title = lesson_page_title(config, grade_label)
    html = html.replace("{{PAGE_TITLE}}", html_escape(page_title, quote=True))
    html = html.replace("{{META_DESCRIPTION}}", html_escape(meta_description, quote=True))
    html = html.replace("{{PERMANENT_URL}}", permanent_url)
    html = html.replace("{{DISPLAY_NUMBER}}", config["displayNumber"])
    html = html.replace("{{DECLARED_PAGE_COUNT}}", str(config["declaredPageCount"]))
    html = html.replace("{{PAGES_LIST}}", pages_list)
    html = html.replace("{{JSONLD}}", schema_for_path(path))
    # صورة الغلاف هي عنصر LCP: تُحمَّل مسبقًا بالمسار نفسه الذي يكتبه
    # render_page_block، فلا مسار ثانٍ يُصان هنا.
    first_image = "/assets/lessons/%s/%s/%s/%s/%s.svg" % (
        config["course"], config["term"], config["chapter"], config["lesson"],
        manifest["pages"][0]["id"])
    html = html.replace("{{FIRST_PAGE_IMAGE}}", html_escape(first_image, quote=True))
    # الختم داخل بناء الصفحة نفسها، فكل مسار يرسم صفحة يخرج مختومًا.
    return stamp_versions(html)


def build_context(config, manifest):
    tmpl = read_text(os.path.join(TOOLS_DIR, "templates", "context.md.tmpl"))
    tmpl = tmpl.replace("\r\n", "\n")
    rows = ["| المعرّف | البايتات | الوصف |", "|---|---|---|"]
    for page in manifest["pages"]:
        rows.append("| %s | %d | %s |" % (
            page["id"], page["bytes"], page["descriptionAr"]))
    table = "\n".join(rows)
    s = config["contextSections"]
    ctx = tmpl
    ctx = ctx.replace("{{CHAPTER}}", config["chapter"])
    ctx = ctx.replace("{{LESSON}}", config["lesson"])
    ctx = ctx.replace("{{MANIFEST_RELPATH}}",
                      manifest_relpath_for(config).replace(os.sep, "/"))
    ctx = ctx.replace("{{PERMANENT_PATH}}", manifest["permanentPath"])
    ctx = ctx.replace("{{ASSET_BASE_PATH}}", manifest["assetBasePath"])
    ctx = ctx.replace("{{COURSE}}", config["course"])
    ctx = ctx.replace("{{TERM}}", config["term"])
    ctx = ctx.replace("{{COURSE_LABEL_AR}}", config["courseLabelAr"])
    ctx = ctx.replace("{{TERM_LABEL_AR}}", config["termLabelAr"])
    ctx = ctx.replace("{{TITLE_AR}}", config["displayTitleAr"])
    ctx = ctx.replace("{{TITLE_EN}}", config["displayTitleEn"])
    ctx = ctx.replace("{{PIVOT_QUESTION_AR}}", config["pivotQuestionAr"])
    ctx = ctx.replace("{{STATUS_AR}}", s["statusAr"])
    ctx = ctx.replace("{{PAGES_NARRATIVE_AR}}", s["pagesNarrativeAr"])
    ctx = ctx.replace("{{PAGES_TABLE_ROWS}}", table)
    ctx = ctx.replace("{{STRUCTURE_SUMMARY_AR}}", s["structureSummaryAr"])
    ctx = ctx.replace("{{CONSTRAINTS_AR}}", s["constraintsAr"])
    ctx = ctx.replace("{{DECIDED_AR}}", s["decidedAr"])
    ctx = ctx.replace("{{UNDECIDED_AR}}", s["undecidedAr"])
    ctx = ctx.replace("{{HOW_TO_USE_AR}}", s["howToUseAr"])
    return ctx


def write_with_ending(path, content, ending):
    content = content.replace("\r\n", "\n")
    if ending == "crlf":
        content = content.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def safe_write(target_path, content, ending, force=False):
    """Write atomically. If target exists with identical bytes, skip unless force."""
    target_path = os.path.abspath(target_path)
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".publish-", suffix=".tmp",
                               dir=os.path.dirname(target_path))
    os.close(fd)
    try:
        write_with_ending(tmp, content, ending)
        if not force and os.path.exists(target_path):
            with open(tmp, "rb") as f1, open(target_path, "rb") as f2:
                if f1.read() == f2.read():
                    os.unlink(tmp)
                    return False
        shutil.move(tmp, target_path)
        return True
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# --- commands ---


def cmd_inventory(config_path, output_path, force=False):
    config = load_config(config_path)
    manifest = build_manifest(config)
    text = manifest_to_text(manifest)
    wrote = safe_write(output_path, text, "lf", force=force)
    print("inventory: %s (wrote=%s)" % (output_path, wrote))
    return 0


def cmd_render(config_path, output_dir, force=False, in_place=False):
    config = load_config(config_path)
    manifest = load_manifest(os.path.join(REPO_ROOT, manifest_relpath_for(config)))
    html = build_html(config, manifest)
    ctx = build_context(config, manifest)
    if in_place:
        html_out = os.path.join(REPO_ROOT, lesson_html_relpath_for(config))
        ctx_out = os.path.join(REPO_ROOT, context_relpath_for(config))
    else:
        html_out = os.path.join(output_dir, config["lesson"] + "_index_regen.html")
        ctx_out = os.path.join(output_dir, config["lesson"] + "_context_regen.md")
    wrote_html = safe_write(html_out, html, "crlf", force=force)
    wrote_ctx = safe_write(ctx_out, ctx, "lf", force=force)
    print("render: %s (wrote=%s)" % (html_out, wrote_html))
    print("render: %s (wrote=%s)" % (ctx_out, wrote_ctx))
    return 0


def _patch_root_html(config, root_html):
    permanent_path = "/courses/%s/%s/%s/%s/" % (
        config["course"], config["term"], config["chapter"], config["lesson"])
    link_text = "%s \u2014 %s" % (config["displayNumber"], config["displayTitleAr"])
    new_link = '<a class="action-link" href="%s">%s</a>' % (permanent_path, link_text)
    existing_marker = '<a class="action-link" href="%s">' % permanent_path
    placeholder = "<p>%s</p>" % link_text
    if existing_marker in root_html:
        return root_html, "already-patched"
    if placeholder not in root_html:
        return None, "placeholder-not-found"
    return root_html.replace(placeholder, new_link), "patched"


def _patch_sitemap(config, sitemap_xml):
    permanent_url = "https://parmaga.com/courses/%s/%s/%s/%s/" % (
        config["course"], config["term"], config["chapter"], config["lesson"])
    if permanent_url in sitemap_xml:
        return sitemap_xml, "already-patched"
    if "</urlset>" not in sitemap_xml:
        return None, "urlset-not-found"
    block = "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (
        permanent_url, datetime.date.today().isoformat())
    new_sitemap = sitemap_xml.replace("</urlset>", block + "</urlset>")
    return new_sitemap, "patched"


def cmd_patch(config_path, output_dir, force=False, in_place=False):
    config = load_config(config_path)
    root_html = read_text(os.path.join(REPO_ROOT, "index.html"))
    sitemap_xml = read_text(os.path.join(REPO_ROOT, "sitemap.xml"))

    new_root, root_status = _patch_root_html(config, root_html)
    if new_root is None:
        print("patch: ERROR: lesson placeholder not found in root index.html",
              file=sys.stderr)
        print("patch: expected placeholder: <p>%s \u2014 %s</p>" % (
            config["displayNumber"], config["displayTitleAr"]), file=sys.stderr)
        return 2

    new_sitemap, sitemap_status = _patch_sitemap(config, sitemap_xml)
    if new_sitemap is None:
        print("patch: ERROR: sitemap structure unexpected", file=sys.stderr)
        return 2

    if in_place:
        root_out = os.path.join(REPO_ROOT, "index.html")
        sm_out = os.path.join(REPO_ROOT, "sitemap.xml")
    else:
        root_out = os.path.join(output_dir, "index_regen.html")
        sm_out = os.path.join(output_dir, "sitemap_regen.xml")

    wrote_root = safe_write(root_out, new_root, "crlf", force=force)
    wrote_sm = safe_write(sm_out, new_sitemap, "lf", force=force)
    print("patch: root %s -> %s (wrote=%s)" % (root_status, root_out, wrote_root))
    print("patch: sitemap %s -> %s (wrote=%s)" % (sitemap_status, sm_out, wrote_sm))
    return 0


def _stamp_after_write():
    """الصفحات المكتوبة بيد تُختم في كل مسار كتابة، فلا تبقى بلا بصمة."""
    for rel in stamp_static_pages():
        print("stamp: %s" % rel)



# ---------------------------------------------------------------------------
# صفحات المنهج (hub): المنهج، الترم، وأربع وحدات. النصوص من مواصفة SEO النهائية
# §2 و§8، وكل رابط درس أو وحدة يُبنى من الإعدادات لا من نسخة ثانية.
# ---------------------------------------------------------------------------

COURSE_PATH = "/courses/programming-ai-baccalaureate-2/"
TERM_PATH = COURSE_PATH + "term-1/"

HUB_COPY = {
    COURSE_PATH: {
        "h1": "البرمجة والذكاء الاصطناعي — الصف الثاني الثانوي، البكالوريا",
        "title": "منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا 2027",
        "desc": "منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا 2027 مجانًا: سبع وحدات على ترمين، والترم الأول منشور كاملًا في أربع وحدات وأربعة عشر درسًا.",
        "intro": [
            "منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي في نظام البكالوريا المصرية، سبع وحدات موزعة على ترمين: الترم الأول أربع وحدات، والترم الثاني ثلاث لم تُنشر بعد.",
            "كل درس منشور يُعرض صفحة بصفحة، ولكل صفحة نصها الكامل بالعربية والإنجليزية، فتقدر تقرا الدرس كاملًا من غير ما تفتح صورة. والمنهج كله مجانًا، بدون حساب ولا تسجيل.",
        ],
    },
    TERM_PATH: {
        "h1": "الترم الأول — أربع وحدات، أربعة عشر درسًا",
        "title": "الترم الأول — البرمجة والذكاء الاصطناعي، الصف الثاني بكالوريا 2027",
        "desc": "الترم الأول من منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا: أربع وحدات، من تكنولوجيا المعلومات والمجتمع إلى تصميم الويب، في أربعة عشر درسًا.",
        "intro": [
            "الترم الأول أربع وحدات، تبدأ من السؤال الأوسع «كيف وصلنا إلى هنا؟» وتنتهي عند تصميم الويب وتقييمه.",
            "الوحدات الأربع منشورة كاملة. اضغط على الوحدة تشوف دروسها، وكل درس فيه صفحاته كاملة ونص كل صفحة بالعربية والإنجليزية.",
        ],
    },
}

TERM2_PATH = COURSE_PATH + "term-2/"

# الترم الثاني أُخرج من الفهرسة بوسم noindex ثم أُعيد بطلب المالك: تصدير Search
# Console أظهر 23 عنوانًا مفهرسًا و10 غير مفهرسة، ولا تُسحب صفحة من الفهرس والموقع
# في هذه السن. الوسم يبقى أداةً متاحة (ADR-0034): القاعدة في build_sitemap
# وcmd_hubs تقرأ الوسم من الصفحة، فمن يضعه لصفحة لاحقة تُخرج تلقائيًّا.
NOINDEX_META = '<meta name="robots" content="noindex">'


# الترم الثاني: ثلاث وحدات، تسع دروس، ولا درس منشور بعد. الأسماء والعناوين من
# نص الرئيسة نفسه لا من إعادة صياغة، ورقم الوحدة هو رقم الفصل: 5-x في chapter-05.
TERM2_UNIT_COPY = [
    ("chapter-05",
     "الوحدة الخامسة: جمع البيانات وتنقيتها",
     "الوحدة الخامسة: جمع البيانات وتنقيتها — البرمجة بكالوريا 2027",
     "ثلاثة دروس في طرق جمع البيانات، وتنقيتها وتحويلها، والبيانات المفتوحة وواجهات برمجة التطبيقات.",
     "نبدأ من المادة الخام: من أين تأتي البيانات، وكيف تُنقّى وتُحوّل قبل أن يصلح تحليلها، ثم ما تتيحه البيانات المفتوحة وواجهات برمجة التطبيقات.",
     "ثلاثة دروس: طرق جمع البيانات، وتنقية البيانات وتحويلها، والبيانات المفتوحة وواجهات برمجة التطبيقات."),
    ("chapter-06",
     "الوحدة السادسة: التحليل والتواصل",
     "الوحدة السادسة: التحليل والتواصل — البرمجة بكالوريا 2027",
     "ثلاثة دروس في الاستدلال الإحصائي، واستخدام تحليل الانحدار وتقييمه، وتمثيل البيانات المرئي والتواصل.",
     "بعد أن تصير البيانات نظيفة يأتي السؤال: ماذا تقول؟ الوحدة تنتقل من الاستدلال الإحصائي إلى الانحدار وتقييمه، ثم إلى تمثيل البيانات المرئي والتواصل بها.",
     "ثلاثة دروس: الاستدلال الإحصائي، واستخدام تحليل الانحدار وتقييمه، وتمثيل البيانات المرئي والتواصل."),
    ("chapter-07",
     "الوحدة السابعة: التعلم الآلي والذكاء الاصطناعي",
     "الوحدة السابعة: التعلم الآلي والذكاء الاصطناعي — البرمجة بكالوريا 2027",
     "ثلاثة دروس في أساسيات التعلم الآلي، والشبكات العصبية والتعلم العميق، ونماذج اللغة الكبيرة والذكاء الاصطناعي التوليدي.",
     "تنتهي السنة عند الآلة التي تتعلم: أساسيات التعلم الآلي، ثم الشبكات العصبية والتعلم العميق، ثم نماذج اللغة الكبيرة والذكاء الاصطناعي التوليدي.",
     "ثلاثة دروس: أساسيات التعلم الآلي، والشبكات العصبية والتعلم العميق، ونماذج اللغة الكبيرة والذكاء الاصطناعي التوليدي."),
]

TERM2_LESSONS = {
    "chapter-05": [("5-1", "طرق جمع البيانات"),
                   ("5-2", "تنقية البيانات وتحويلها"),
                   ("5-3", "البيانات المفتوحة وواجهات برمجة التطبيقات")],
    "chapter-06": [("6-1", "الاستدلال الإحصائي"),
                   ("6-2", "استخدام تحليل الانحدار وتقييمه"),
                   ("6-3", "تمثيل البيانات المرئي والتواصل")],
    "chapter-07": [("7-1", "أساسيات التعلم الآلي"),
                   ("7-2", "الشبكات العصبية والتعلم العميق"),
                   ("7-3", "نماذج اللغة الكبيرة والذكاء الاصطناعي التوليدي")],
}

TERM2_COPY = {
    "h1": "الترم الثاني — ثلاث وحدات، تسعة دروس",
    "title": "الترم الثاني — البرمجة والذكاء الاصطناعي، الصف الثاني بكالوريا 2027",
    "desc": "الترم الثاني من منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا: ثلاث وحدات في جمع البيانات وتحليلها والتعلم الآلي، تسعة دروس لم تُنشر بعد.",
    "intro": [
        "الترم الثاني ثلاث وحدات: جمع البيانات وتنقيتها، ثم التحليل والتواصل، ثم التعلم الآلي والذكاء الاصطناعي.",
        "دروس هذا الترم لم تُنشر بعد. تُنشر الدروس تدريجيًا بعد كل Session أوفلاين، ويظهر هنا رابط كل درس لحظة نشره.",
    ],
}

UNIT_COPY = [
    ("chapter-01",
     "الوحدة الأولى: تكنولوجيا المعلومات والمجتمع",
     "الوحدة الأولى: تكنولوجيا المعلومات والمجتمع — البرمجة بكالوريا 2027",
     "أربعة دروس في تطور تكنولوجيا المعلومات والتحول الاجتماعي، وكيف يعمل الذكاء الاصطناعي، وأين يُستخدم، وما القضايا الأخلاقية التي يطرحها.",
     "نبدأ من السؤال الأوسع: كيف وصلنا إلى هنا؟ الوحدة الأولى تتبع مراحل تطور تكنولوجيا المعلومات وأثر كل مرحلة على المجتمع، ثم تنتقل إلى الذكاء الاصطناعي نفسه: كيف يعمل، وأين يُستخدم في الحياة اليومية والصناعة، وما القضايا الأخلاقية التي يطرحها.",
     "أربعة دروس: تطور تكنولوجيا المعلومات، وكيف يعمل الذكاء الاصطناعي، وأين يُستخدم، والقضايا الأخلاقية."),
    ("chapter-02",
     "الوحدة الثانية: الأمن السيبراني",
     "الوحدة الثانية: الأمن السيبراني — البرمجة بكالوريا 2027",
     "ثلاثة دروس في التشفير والمصادقة، وتصميم أمان الشبكات، والاستجابة للحوادث وإدارة المخاطر، من منهج البرمجة والذكاء الاصطناعي للصف الثاني الثانوي بكالوريا.",
     "الأمن السيبراني: كيف تُحمى الاتصالات والخدمات، وكيف تُصمَّم الشبكة بحيث يصمد النظام حتى لو سقط أحد دفاعاته، وكيف تُدار الأزمة بعد وقوعها.",
     "ثلاثة دروس: التشفير والمصادقة، وتصميم أمان الشبكات، والاستجابة للحوادث وإدارة المخاطر."),
    ("chapter-03",
     "الوحدة الثالثة: تطبيقات الويب",
     "الوحدة الثالثة: تطبيقات الويب — البرمجة بكالوريا 2027",
     "ثلاثة دروس في بنية تطبيقات الويب وطبقاتها، وطرق اتصال العميل بالخادم، وأساسيات الواجهة الأمامية بـ HTML وCSS وJavaScript.",
     "تطبيقات الويب: كيف يُبنى التطبيق، وكيف تعمل طبقاته الثلاث معًا، وكيف يتواصل العميل والخادم، ثم الأساس الذي تقوم عليه الواجهة الأمامية: HTML وCSS وJavaScript.",
     "ثلاثة دروس: بنية تطبيقات الويب، وطرق اتصال العميل بالخادم، وأساسيات الواجهة الأمامية."),
    ("chapter-04",
     "الوحدة الرابعة: تصميم الويب والوسائط",
     "الوحدة الرابعة: تصميم الويب والوسائط — البرمجة بكالوريا 2027",
     "أربعة دروس في أنواع الوسائط واختيار المناسب منها، وتصميم المعلومات وتجربة المستخدم، وتقييم المواقع، وتحسينها على نحو متكرر.",
     "تصميم الويب والوسائط: كيف تختار الوسيلة المناسبة لغرض وجمهور، وكيف يُخطَّط للموقع حول مستخدميه، وكيف يُقيَّم، ولماذا يكون تحسينه عملية مستمرة لا مهمة تُنجز مرة واحدة.",
     "أربعة دروس: أنواع الوسائط، وتصميم المعلومات وتجربة المستخدم، وتقييم المواقع، وتحسينها على نحو متكرر."),
]


def _hub_lessons():
    """دروس كل وحدة من الإعدادات: الرمز، العنوان، والسؤال المحوري."""
    by_unit = {}
    for path in sorted(glob.glob(os.path.join(TOOLS_DIR, "publish_configs", "**", "*.json"),
                                 recursive=True)):
        config = load_config(path)
        by_unit.setdefault(config["chapter"], []).append({
            "href": "/courses/%s/%s/%s/%s/" % (config["course"], config["term"],
                                               config["chapter"], config["lesson"]),
            "code": config["displayNumber"],
            "title": config["displayTitleAr"],
            "pivot": config["pivotQuestionAr"],
        })
    for entries in by_unit.values():
        entries.sort(key=lambda e: e["code"])
    return by_unit


def _crumb(items):
    """مسار التصفح: خطوات من الجذر إلى الصفحة، والفاصل سهم إلى داخل المسار.

    الفاصل وسم بـaria-hidden لا محتوى CSS: قارئ الشاشة لا ينطق السهم، ولا يتوقف
    ذلك على دعم المتصفح لبديل المحتوى المولَّد.
    """
    # الفاصل يتبع العنصر الذي قبله لا الذي بعده: عند الالتفاف يقع الكسر بين
    # عنصرين، فلا يبدأ سطرٌ بسهم يبدو كأنه سقط من سطره.
    rows = []
    last = len(items) - 1
    for index, (label, url) in enumerate(items):
        sep = ('<span class="crumb-sep" aria-hidden="true">&#8249;</span>'
               if index < last else "")
        if url:
            rows.append('<li><a href="%s">%s</a>%s</li>'
                        % (html_escape(url, quote=True), html_escape(label), sep))
        else:
            rows.append('<li><span aria-current="page">%s</span>%s</li>'
                        % (html_escape(label), sep))
    return "\r\n".join(rows)


def _lesson_card(entry):
    """بطاقة درس بمكوّنات الرئيسة: معاينة الصفحة الأولى، ثم السؤال رابطًا."""
    preview = entry["href"].replace("/courses/", "/assets/lessons/") + "page-001.svg"
    return (
        '<li class="home-lesson-card">\n'
        '<img class="home-lesson-preview" src="%s" width="1080" height="1350" '
        'loading="lazy" decoding="async" alt="">\n'
        '<p class="home-lesson-title">\n'
        '<a class="action-link" href="%s">\n'
        '<span class="home-lesson-sr-title">%s. </span>\n'
        '<span class="home-lesson-question" dir="rtl">%s</span>\n'
        '</a>\n</p>\n</li>'
        % (html_escape(preview, quote=True), html_escape(entry["href"], quote=True),
           html_escape(entry["title"]), html_escape(entry["pivot"])))


def _unit_block(unit_h1, entries, section_id, level=2, heading=True, unit_href=None):
    """وحدة كما تعرضها الرئيسة: عنوانها ثم شبكة بطاقات دروسها.

    على صفحة الترم يحمل عنوان الوحدة رابطًا إلى صفحتها: الصفحة تقول «اضغط على
    الوحدة تشوف دروسها» ولا وحدة فيها رابط، وهذه الوحدة الوحيدة التي تعرف
    طريقها. المقياس والوزن واللون كما هما، والخط عند التحويم أو التركيز وحده.
    """
    cards = "\n".join(_lesson_card(e) for e in entries)
    if heading:
        title = html_escape(unit_h1)
        if unit_href:
            title = ('<a class="hub-nav-primary" href="%s">%s</a>'
                     % (html_escape(unit_href, quote=True), title))
        head = ('<section class="page-section" aria-labelledby="%s">\n'
                '<h%d id="%s" class="home-unit-title">%s</h%d>\n'
                % (section_id, level, section_id, title, level))
    else:
        head = '<section class="page-section" aria-label="دروس الوحدة">\n'
    return head + ('<ul class="home-lesson-grid" role="list">\n%s\n</ul>\n</section>' % cards)


def _unit_lesson_rows(entries):
    """دروس الوحدة صفوفًا تحت صفّها في صفحة المنهج: الرمز والعنوان وحدهما.

    الصف نفسه الذي يعرضه شريط «الدروس» في صفحة الدرس: الصنف والبنية والحدّ
    والحشو كما هي، فلا صنف جديد ولا سطر في الورقة. ولا وصف هنا: الموقع يكرر
    الوصف الواحد في ست صفحات، ونسخة خامسة عشر منه تزيد التكرار الذي رصده
    تدقيق الموقع بدل أن تحلّه. والعنوان من إعداد الدرس نفسه، لا نصًّا مكتوبًا
    هنا، فلا ينفصل عمّا تعرضه صفحة الدرس.
    """
    if not entries:
        return ""
    rows = []
    for index, entry in enumerate(entries, 1):
        rows.append(
            '<li class="lesson-picker-item" data-lesson-id="%s">'
            '<a class="lesson-picker-link" href="%s">'
            '<span class="lesson-picker-head">'
            '<span class="lesson-picker-code">الدرس %s</span>'
            '<span class="lesson-picker-title">%s</span>'
            '</span></a></li>'
            % (html_escape(entry["href"], quote=True), html_escape(entry["href"], quote=True),
               arabic_ordinal(index), html_escape(entry["title"])))
    return '<ol class="lesson-picker-list" role="list">%s</ol>' % "".join(rows)


def indexable_hub_pages(pages):
    """صفحات المنهج التي تدخل sitemap.xml: كل صفحة لا تحمل وسم noindex.

    كاتب الخريطة الثاني هو cmd_hubs، وكان يضيف كل صفحة منهج لا تجد لها مدخلًا،
    فيُعيد صفحةً أخرجها build_sitemap بالوسم نفسه. القاعدة هنا أيضًا من الوسم،
    لا من قائمة: الكاتبان يقرآن ما في الصفحة، فلا يتناقضان.
    """
    return [(path, html) for path, html in pages if NOINDEX_META not in html]


def build_hub_pages():
    """يرجع [(مسار, html)] لصفحات المنهج الست، مبنيّة من القالب والنصوص أعلاه."""
    template = read_text(os.path.join(TOOLS_DIR, "templates", "hub-page.html.tmpl")).replace("\r\n", "\n")
    css_path = Path(REPO_ROOT) / "assets" / "css" / "parmaga.css"
    css_version = hashlib.sha256(css_path.read_bytes()).hexdigest()[:8] if css_path.is_file() else ""
    lessons = _hub_lessons()
    pages = []

    def render(path, title, h1, desc, intro, sections, crumb, script="", robots="",
               playlist=""):
        html = template
        html = html.replace("{{HUB_TITLE}}", html_escape(title, quote=True))
        html = html.replace("{{HUB_DESCRIPTION}}", html_escape(desc, quote=True))
        html = html.replace("{{HUB_URL}}", "https://parmaga.com" + path)
        html = html.replace("{{HUB_H1}}", html_escape(h1))
        html = html.replace("{{HUB_INTRO}}", " ".join(html_escape(p) for p in intro))
        html = html.replace("{{HUB_PLAYLIST}}", playlist)
        html = html.replace("{{HUB_SECTIONS}}", sections)
        html = html.replace("{{HUB_CRUMB}}", crumb)
        html = html.replace("{{HUB_ROBOTS}}", robots)
        html = html.replace("{{CSS_VERSION}}", css_version)
        html = html.replace("{{ACADEMIC_YEAR}}", ACADEMIC_YEAR)
        html = stamp_versions(html, css_version)
        html = html.replace("{{JSONLD}}", schema_for_path(path))
        html = html.replace("{{HUB_SCRIPT}}", script)
        return path, html.replace("\n", "\r\n")

    # المنهج: الترم، ثم الوحدات الأربع في شريط صفحة الدرس نفسه
    course = HUB_COPY[COURSE_PATH]
    # الوحدة عنوان كما في الرئيسة، لا صفًّا كصفوف الدروس: الصنف نفسه والبنية
    # نفسها (h + home-unit-title + home-unit-label ثم اسم الوحدة)، ودروسها
    # تحته. الصفّ كان يلبس ثوب الدرس فلا يفرّقه إلا الإزاحة، والعنوان يفرّقه
    # بالمستوى والوزن والوسم.
    items = []
    for chapter, unit_h1, _t, _d, _i, _context in UNIT_COPY:
        label, name = unit_h1.split(": ", 1)
        items.append(
            '<h3 class="home-unit-title">'
            '<a class="hub-nav-secondary" href="%s%s/">'
            '<span><span class="home-unit-label">%s:</span> %s</span>'
            '</a></h3>\n%s'
            % (TERM_PATH, chapter, html_escape(label), html_escape(name),
               _unit_lesson_rows(lessons.get(chapter, []))))
    # Variant B: the picker's own rows as content on the page, no bar, no dialog.
    sections = ('<section class="page-section hub-index" aria-labelledby="term-1">\n'
                '<h2 id="term-1" class="home-unit-title">'
                '<a class="hub-nav-primary" href="%s"><span>'
                '<span class="home-unit-label">الترم الأول:</span>'
                ' أربع وحدات، أربعة عشر درسًا.</span></a></h2>\n'
                '<div class="hub-measure">\n<ol class="lesson-picker-list" role="list">\n'
                % TERM_PATH
                + "\n".join(items) + '\n</ol>\n</div>\n</section>')
    # الترم الثاني في الصفحة نفسها، بالشكل نفسه وبلا رابط: صفوفه نص لا هدف نقر،
    # فلا href ولا بديل ولا حالة تحويم ولا مؤشر يد. الغلاف يحمل الصنف نفسه فيأخذ
    # الحدّ والحشو والمقاس ذاتهما، ويُضاف cursor: default وحده في الورقة.
    term2_items = []
    for chapter, unit_h1, _t, _d, _i, _c in TERM2_UNIT_COPY:
        label, name = unit_h1.split(": ", 1)
        term2_items.append(
            '<h3 class="home-unit-title">'
            '<span class="home-unit-label">%s:</span> %s'
            '</h3>'
            % (html_escape(label), html_escape(name)))
    sections += ('\n<section class="page-section hub-index" aria-labelledby="term-2">\n'
                 '<h2 id="term-2" class="home-unit-title">'
                 '<a class="hub-nav-primary" href="' + TERM2_PATH + '"><span>'
                 '<span class="home-unit-label">الترم الثاني:</span> ثلاث وحدات، تسعة دروس.'
                 '</span></a></h2>\n'
                 '<div class="hub-measure">\n'
                 + "\n".join(term2_items) + '\n</div>\n</section>')
    pages.append(render(COURSE_PATH, course["title"], course["h1"], course["desc"],
                        course["intro"], sections,
                        _crumb([("الرئيسية", "/"), ("المنهج", None)])))

    # الترم: الوحدات الأربع، كل وحدة عنوانها ثم بطاقات دروسها
    term = HUB_COPY[TERM_PATH]
    blocks = [_unit_block(unit_h1, lessons.get(chapter, []), "unit-%d" % i,
                          unit_href=TERM_PATH + chapter + "/")
              for i, (chapter, unit_h1) in enumerate([(c[0], c[1]) for c in UNIT_COPY], 1)]
    pages.append(render(TERM_PATH, term["title"], term["h1"], term["desc"], term["intro"],
                        "\n".join(blocks),
                        _crumb([("الرئيسية", "/"), ("المنهج", COURSE_PATH), ("الترم الأول", None)])))

    # الترم الثاني: وحداته الثلاث ودروسه التسعة نصًّا بلا روابط، فلا شيء يوهم
    # بأنه قابل للنقر ويقود إلى 404. تُبنى الصفحة الآن ليكون للترم عنوان دائم
    # قبل أن يصل أول درس، وتُضاف البطاقات وحدها عند النشر.
    term2_units = []
    for chapter, unit_h1, unit_title, unit_desc, unit_intro, _c in TERM2_UNIT_COPY:
        published = lessons.get(chapter, [])
        published_codes = {entry["code"] for entry in published}
        cards = _unit_block(unit_h1, published, chapter, heading=False) if published else ""
        rows = "\n".join('<p>%s — %s</p>' % (html_escape(code), html_escape(title))
                         for code, title in TERM2_LESSONS[chapter]
                         if code not in published_codes)
        # عنوان الوحدة: نصّ ما دامت لم تُنشر، وزر الترم نفسه حين تُنشر دروسها،
        # فقاعدة صفحة الترم تُطبَّق هنا يوم يصل أول درس بلا عمل إضافي.
        head = html_escape(unit_h1)
        if published:
            head = ('<a class="hub-nav-primary" href="%s%s/">%s</a>'
                    % (TERM2_PATH, chapter, html_escape(unit_h1)))
        term2_units.append(
            '<section class="page-section" aria-labelledby="%s">\n'
            '<h2 id="%s" class="home-unit-title">%s</h2>\n%s%s\n</section>'
            % (chapter, chapter, head, rows, cards))
        # صفحة الوحدة تُبنى حين يوجد درس منشور فيها وحده: صفحة وحدة بلا درس
        # منشور صفحة رقيقة بلا مضمون، ومكانها في صفحة الترم حتى يُنشر أول درس.
        if published:
            pages.append(render(TERM2_PATH + chapter + "/", unit_title, unit_h1, unit_desc,
                                [unit_intro],
                                _unit_block(unit_h1, published, "lessons", heading=False),
                                _crumb([("الرئيسية", "/"), ("المنهج", COURSE_PATH),
                                        ("الترم الثاني", TERM2_PATH),
                                        (unit_h1.split(": ", 1)[0], None)])))
    term2_sections = ('<p class="home-unpublished-note">دروس هذا الترم لم تُنشر بعد.</p>\n'
                      if not any(lessons.get(c[0]) for c in TERM2_UNIT_COPY)
                      else '')
    term2_sections += "\n".join(term2_units)
    pages.append(render(TERM2_PATH, TERM2_COPY["title"], TERM2_COPY["h1"], TERM2_COPY["desc"],
                        TERM2_COPY["intro"], term2_sections,
                        _crumb([("الرئيسية", "/"), ("المنهج", COURSE_PATH), ("الترم الثاني", None)])))

    # الوحدة: بطاقات دروسها وحدها
    playlists = lesson_videos().get("units", {})
    for chapter, unit_h1, unit_title, unit_desc, unit_intro, _context in UNIT_COPY:
        path = TERM_PATH + chapter + "/"
        unit_sections = _unit_block(unit_h1, lessons.get(chapter, []), "lessons", heading=False)
        playlist = playlists.get(chapter)
        playlist_block = ""
        if playlist:
            # قائمة التشغيل في أعلى صفحة الوحدة، بالشكل نفسه الذي عليه فيديو
            # الدرس (ملصق 16:9 وزر تشغيل)، ووجهتها يوتيوب في تبويب جديد.
            # الملصق ملف لنا بزر تشغيل مخبوز فيه، فلا شيء يُطلب من يوتيوب قبل الضغط.
            unit_label = unit_h1.split(": ", 1)[0]
            playlist_block = (
                '<section class="lesson-video" aria-labelledby="unit-playlist-title">\n'
                '<h2 class="lesson-video-title" id="unit-playlist-title">قائمة تشغيل الوحدة</h2>\n'
                '<a class="lesson-video-facade" '
                'href="https://www.youtube.com/playlist?list=%s" '
                'target="_blank" rel="noopener">\n'
                '<img class="lesson-video-poster" '
                'src="/assets/images/videos/playlist-%s.webp" '
                'width="1280" height="720" alt="قائمة تشغيل %s على يوتيوب" '
                'decoding="async">\n'
                '</a>\n'
                '</section>'
                % (html_escape(playlist, quote=True), chapter, html_escape(unit_label)))
        pages.append(render(path, unit_title, unit_h1, unit_desc, [unit_intro],
                            unit_sections,
                            _crumb([("الرئيسية", "/"), ("المنهج", COURSE_PATH),
                                    ("الترم الأول", TERM_PATH),
                                    (unit_h1.split(": ", 1)[0], None)]),
                            playlist=playlist_block))
    return pages


def cmd_hubs(in_place=False, output_dir=None, force=False):
    # وصف المقرر يُحسب قبل بناء الصفحات، فلا يُبنى منه نصٌّ قديم.
    synced = sync_course_description()
    if synced:
        print("hubs: course description recomputed in %d nodes" % synced)
    pages = build_hub_pages()
    for path, html in pages:
        rel = path.strip("/") + "/index.html"
        target = os.path.join(REPO_ROOT, rel) if in_place else os.path.join(output_dir, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        safe_write(target, html, "crlf", force=force)
        print("hubs: %s -> %s" % (path, target))
    sitemap_path = os.path.join(REPO_ROOT, "sitemap.xml")
    sitemap = read_text(sitemap_path)
    for path, _html in indexable_hub_pages(pages):
        url = "https://parmaga.com" + path
        # المطابقة على <loc> كاملة: مسار المنهج بادئة لكل مسار درس، فالبحث عن
        # السلسلة وحدها يجده داخل مسار الدرس ويظنّه مضافًا.
        if "<loc>%s</loc>" % url in sitemap:
            continue
        block = "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (
            url, datetime.date.today().isoformat())
        sitemap = sitemap.replace("</urlset>", block + "</urlset>")
    safe_write(sitemap_path, sitemap, "lf", force=True)
    print("hubs: sitemap updated")
    for rel in stamp_static_pages():
        print("hubs: stamped %s" % rel)
    return 0

def cmd_verify(config_path):
    config = load_config(config_path)
    return verify_lesson.main([REPO_ROOT])


def cmd_all(config_path, output_dir, force=False, in_place=False):
    config = load_config(config_path)
    canonical = os.path.join(REPO_ROOT, manifest_relpath_for(config))

    # 0. new lesson (ADR-0024 K1): no canonical Manifest yet. render reads the
    #    Manifest from its canonical path only, so it is created in place only.
    if not os.path.exists(canonical):
        if not in_place:
            print("all: canonical manifest missing: %s; rerun with --in-place "
                  "to create it" % canonical, file=sys.stderr)
            return 1
        rc = cmd_inventory(config_path, canonical)
        if rc != 0:
            return rc
        print("all: manifest created at canonical path")

    # 1. inventory -> /tmp, compare with canonical
    tmp_manifest = os.path.join(tempfile.gettempdir(), "publish_all_manifest.json")
    rc = cmd_inventory(config_path, tmp_manifest, force=True)
    if rc != 0:
        return rc
    with open(tmp_manifest, "rb") as f1, open(canonical, "rb") as f2:
        if f1.read() != f2.read():
            print("all: MANIFEST DIFFERS from canonical; stopping", file=sys.stderr)
            return 1
    print("all: manifest matches canonical")

    # 2. render
    rc = cmd_render(config_path, output_dir, force=force, in_place=in_place)
    if rc != 0:
        return rc

    # 3. patch
    rc = cmd_patch(config_path, output_dir, force=force, in_place=in_place)
    if rc != 0:
        return rc

    # 4. verify
    _stamp_after_write()
    return cmd_verify(config_path)


def main(argv):
    parser = argparse.ArgumentParser(prog="publish_lesson.py")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_inv = sub.add_parser("inventory")
    p_inv.add_argument("config")
    p_inv.add_argument("--output", required=True)
    p_inv.add_argument("--force", action="store_true")

    p_ren = sub.add_parser("render")
    p_ren.add_argument("config")
    p_ren.add_argument("--output-dir")
    p_ren.add_argument("--in-place", action="store_true")
    p_ren.add_argument("--force", action="store_true")

    p_pat = sub.add_parser("patch")
    p_pat.add_argument("config")
    p_pat.add_argument("--output-dir")
    p_pat.add_argument("--in-place", action="store_true")
    p_pat.add_argument("--force", action="store_true")

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("config")

    p_all = sub.add_parser("all")
    p_all.add_argument("config")
    p_all.add_argument("--output-dir")
    p_all.add_argument("--in-place", action="store_true")
    p_all.add_argument("--force", action="store_true")

    p_hub = sub.add_parser("hubs")
    p_hub.add_argument("--output-dir")
    p_hub.add_argument("--in-place", action="store_true")
    p_hub.add_argument("--force", action="store_true")

    args = parser.parse_args(argv)

    def _resolve_outdir(args):
        if getattr(args, "in_place", False):
            return None
        if not getattr(args, "output_dir", None):
            print("ERROR: --output-dir required unless --in-place is given",
                  file=sys.stderr)
            sys.exit(2)
        return args.output_dir

    if args.cmd == "inventory":
        return cmd_inventory(args.config, args.output, force=args.force)
    if args.cmd == "render":
        return cmd_render(args.config, _resolve_outdir(args),
                          force=args.force, in_place=args.in_place)
    if args.cmd == "patch":
        return cmd_patch(args.config, _resolve_outdir(args),
                         force=args.force, in_place=args.in_place)
    if args.cmd == "verify":
        return cmd_verify(args.config)
    if args.cmd == "all":
        return cmd_all(args.config, _resolve_outdir(args),
                       force=args.force, in_place=args.in_place)
    if args.cmd == "hubs":
        return cmd_hubs(in_place=args.in_place, output_dir=_resolve_outdir(args),
                        force=args.force)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
