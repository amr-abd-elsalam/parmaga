#!/usr/bin/env python3
"""يبني sitemap.xml من الصفحات الموجودة على القرص، ويكتب lastmod حقيقيًّا لكل واحدة.

lastmod ليس تاريخ التشغيل. هو تاريخ آخر التزام غيّر محتوى الصفحة فعلًا: أي سطر
في فرق الالتزام ليس سطر بصمة الورقة. والختم وحده (`parmaga.css?v=...`) يُعيد
كتابة اثنتين وعشرين صفحة في كل تغيير CSS، فلو أُخذ تاريخ الالتزام كما هو
لتساوى كل الصفحات بيوم واحد في كل مرة، ولفقد lastmod معناه.

    python3 tools/build_sitemap.py            # يكتب sitemap.xml
    python3 tools/build_sitemap.py --check    # يفشل إن خالف الملفُ القرصَ أو التاريخَ
"""

import argparse
import datetime
import difflib
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

BASE_URL = "https://parmaga.com"
SITEMAP_REL = "sitemap.xml"
SKIP_DIRS = {".git", "docs", "tools", "tests", "assets", "node_modules", "__pycache__"}
HASH_LINE = re.compile(r"parmaga\.css\?v=[0-9a-f]+")
LOC_RE = re.compile(r"<loc>([^<]*)</loc>")
LASTMOD_RE = re.compile(r"<lastmod>([^<]*)</lastmod>")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# الصفحة التي تحمل هذا الوسم لا تُفهرس، فلا تُدرج في الخريطة. القاعدة هي الوسم
# نفسه في الصفحة، لا قائمة استثناءات هنا: من يضع الوسم يُخرج الصفحة، ومن يرفعه
# يُدخلها، ولا قائمتان تتباعدان. والترتيب حرّ داخل الوسم.
NOINDEX_RE = re.compile(
    r'<meta(?=[^>]*\bname="robots")(?=[^>]*\bcontent="[^"]*\bnoindex\b)[^>]*>', re.I)


def run_git(args, root):
    try:
        out = subprocess.run(["git"] + args, cwd=root, capture_output=True, text=True)
    except OSError:
        return None
    if out.returncode != 0:
        return None
    return out.stdout


def history_is_complete(root):
    """التاريخ الكامل وحده يسمح بحساب lastmod. النسخة السطحية تُعيد None."""
    shallow = run_git(["rev-parse", "--is-shallow-repository"], root)
    if shallow is None:
        return False
    return shallow.strip() == "false"


def pages_on_disk(root):
    """كل صفحة لها ملف index.html، بمسارها النسبي، دون مجلدات الأدوات والأصول."""
    found = []
    for current, dirs, files in os.walk(root):
        rel_dir = os.path.relpath(current, root)
        if rel_dir == ".":
            rel_dir = ""
        depth0 = rel_dir.split(os.sep)[0] if rel_dir else ""
        dirs[:] = [d for d in dirs if not (depth0 == "" and d in SKIP_DIRS) and d not in SKIP_DIRS]
        if "index.html" in files:
            rel = os.path.join(rel_dir, "index.html") if rel_dir else "index.html"
            found.append(rel.replace(os.sep, "/"))
    return sorted(found)


def is_noindex(root, rel_path):
    """هل تحمل الصفحة وسم noindex؟ تُقرأ كما تُخدَم، لا من قائمة مكتوبة."""
    try:
        with open(os.path.join(root, rel_path), encoding="utf-8") as handle:
            return bool(NOINDEX_RE.search(handle.read()))
    except OSError:
        return False


def indexable_pages(root):
    """صفحات القرص التي يُسمح بفهرستها، بالمسار النسبي، بترتيب ثابت."""
    return [rel for rel in pages_on_disk(root) if not is_noindex(root, rel)]


def url_for(rel_path):
    directory = os.path.dirname(rel_path)
    return BASE_URL + "/" if not directory else "%s/%s/" % (BASE_URL, directory)


def changed_lines(diff):
    """أسطر الفرق التي تغيّرت فعلًا، دون رؤوس الملفات."""
    return [
        line for line in diff.splitlines()
        if (line.startswith("+") or line.startswith("-"))
        and not line.startswith("+++")
        and not line.startswith("---")
    ]


def fingerprint_only(changed):
    """هل كل ما تغيّر هو بصمة الورقة؟ تُحيَّد البصمة ثم تُقارن الأسطر.

    المقارنة على مجموع الأسطر لا على كل سطر وحده: سطر يحمل نصًّا جديدًا وبصمة
    جديدة ليس تغييرًا في البصمة وحدها.
    """
    def neutral(line):
        return HASH_LINE.sub("parmaga.css?v=*", line[1:])

    removed = sorted(neutral(line) for line in changed if line.startswith("-"))
    added = sorted(neutral(line) for line in changed if line.startswith("+"))
    return removed == added


def worktree_content_changed(root, rel_path):
    """True إن غيّرت الشجرةُ محتوى الصفحة، وFalse إن كان التغيير بصمةً وحدها."""
    changed = []
    for args in (
        ["diff", "--unified=0", "--", rel_path],
        ["diff", "--cached", "--unified=0", "--", rel_path],
    ):
        diff = run_git(args, root)
        if diff is None:
            return None
        changed += changed_lines(diff)
    return bool(changed) and not fingerprint_only(changed)


def last_committed_content_change(root, rel_path):
    """(تاريخ, بصمة) آخر التزام غيّر محتوى الصفحة بما ليس بصمة الورقة."""
    commits = run_git(["log", "--format=%H", "--follow", "--", rel_path], root)
    if not commits:
        return None, None
    for sha in commits.split():
        diff = run_git(["show", "--format=", "--unified=0", sha, "--", rel_path], root)
        if diff is None:
            return None, None
        changed = changed_lines(diff)
        if changed and not fingerprint_only(changed):
            date = run_git(["show", "-s", "--format=%cI", sha], root)
            if not date:
                return None, None
            return date.strip()[:10], sha[:8]
    return None, None


def content_change_date(root, rel_path, today):
    """تاريخ آخر تغيير حقيقي في محتوى الصفحة، لا تاريخ التشغيل.

    القاعدة: لا يُكتب تاريخ لصفحة لم يتغيّر محتواها. صفحة معدَّلة في الشجرة لأن
    الختم وحده أعاد كتابة `parmaga.css?v=...` ليست صفحة تغيّرت؛ تأخذ تاريخ آخر
    التزام غيّر محتواها فعلًا. بغير ذلك يكتب sitemap.xml تاريخًا لا يسنده أي
    تغيير، وهو ما فعله هذا الملف حين كُتبت 2026-12-23 لثلاث صفحات لم تُمسّ،
    وخالف ADR-0004 سطر 445. ويسقط الفحص الصارم في نسخة سطحية، فمرّ الخطأ في CI
    ولم يظهر إلا في نسخة كاملة التاريخ — لذلك الحماية هنا، عند كتابة التاريخ.

    تاريخ اليوم يبقى صادقًا في حالتين فقط: صفحة جديدة لا تاريخ لها، وصفحة تغيّر
    محتواها في الشجرة الآن تغييرًا ليس بصمة.
    """
    status = run_git(["status", "--porcelain", "--", rel_path], root)
    if status is None:
        return today, "git-unavailable"
    if status.strip().startswith("??"):
        return today, "no-history"
    if status.strip():
        changed = worktree_content_changed(root, rel_path)
        if changed is None:
            return today, "git-error"
        if changed:
            return today, "uncommitted-content"
        date, sha = last_committed_content_change(root, rel_path)
        if date is None:
            return today, "uncommitted-fingerprint-no-history"
        return date, "uncommitted-fingerprint %s" % sha
    date, sha = last_committed_content_change(root, rel_path)
    if date is None:
        return today, "no-history"
    return date, sha


def existing_entries(text):
    """ترتيب العناوين الحالي، وقيم lastmod الحالية، من الملف القائم."""
    order, lastmods = [], {}
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = LOC_RE.search(block)
        if not loc:
            continue
        url = loc.group(1).strip()
        if url not in order:
            order.append(url)
        stamp = LASTMOD_RE.search(block)
        if stamp:
            lastmods[url] = stamp.group(1).strip()
    return order, lastmods


def build(root, previous_text, complete_history):
    """(نص sitemap المتوقع، خريطة lastmod، تقرير) — الحساب نفسه في الوضعين."""
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    pages = indexable_pages(root)
    by_url = {url_for(rel): rel for rel in pages}
    order, previous_lastmods = existing_entries(previous_text)
    ordered = [url for url in order if url in by_url]
    ordered += sorted(url for url in by_url if url not in ordered)

    lastmods, notes = {}, {}
    for url in ordered:
        rel = by_url[url]
        if complete_history:
            lastmods[url], notes[url] = content_change_date(root, rel, today)
        else:
            lastmods[url] = previous_lastmods.get(url, today)
            notes[url] = "shallow-history-preserved"

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in ordered:
        lines.append("  <url>")
        lines.append("    <loc>%s</loc>" % url)
        lines.append("    <lastmod>%s</lastmod>" % lastmods[url])
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n", lastmods, notes


def live_problems(urls, timeout=20):
    """كل عنوان في الخريطة يجب أن يستجيب 200 على النطاق الحقيقي.

    هذا فحص ما بعد النشر لا فحص طلب الدمج: صفحة درس جديدة لا تكون مخدومة قبل
    الدمج، فيفشل الفحص لأجلها لا لأجل خطأ. ولا يُشغَّل في CI لأن ADR-0015 يمنع
    شبكة خارجية هناك.
    """
    problems = []
    for url in urls:
        request = urllib.request.Request(url, method="GET", headers={"User-Agent": "parmaga-sitemap-check"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    problems.append("loc does not return 200: %s -> %s" % (url, response.status))
        except urllib.error.HTTPError as error:
            problems.append("loc does not return 200: %s -> %s" % (url, error.code))
        except Exception as error:  # noqa: BLE001 - any transport failure is a failed check
            problems.append("loc is not reachable: %s -> %s" % (url, error))
    return problems


def check(root, text, complete_history):
    """أخطاء بنيوية صريحة، ثم مقارنة كاملة بين المتوقع والموجود."""
    problems = []
    pages = pages_on_disk(root)
    noindex = {url_for(rel) for rel in pages if is_noindex(root, rel)}
    on_disk = {url_for(rel): rel for rel in pages if url_for(rel) not in noindex}
    order, lastmods = existing_entries(text)

    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = LOC_RE.search(block)
        if not loc:
            problems.append("url block without <loc>")
            continue
        url = loc.group(1).strip()
        if not LASTMOD_RE.search(block):
            problems.append("missing lastmod: %s" % url)
        if url not in on_disk:
            if url in noindex:
                problems.append("entry for a noindex page: %s" % url)
            else:
                problems.append("entry without a page on disk: %s" % url)
        if not url.startswith(BASE_URL + "/") or not url.endswith("/"):
            problems.append("not a canonical trailing-slash URL: %s" % url)
    for url, rel in sorted(on_disk.items()):
        if url not in order:
            problems.append("page on disk without an entry: %s (%s)" % (url, rel))
    for url in order:
        stamp = lastmods.get(url)
        if stamp and not DATE_RE.match(stamp):
            problems.append("lastmod is not YYYY-MM-DD: %s -> %s" % (url, stamp))

    expected, _lastmods, _notes = build(root, text, complete_history)
    if expected != text:
        diff = list(difflib.unified_diff(
            text.splitlines(), expected.splitlines(),
            fromfile=SITEMAP_REL, tofile=SITEMAP_REL + " (expected)", lineterm="", n=1))
        problems.append("file does not match what the generator produces:\n" + "\n".join(diff[:60]))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build or check sitemap.xml.")
    parser.add_argument("root", nargs="?", default=".", help="repository root")
    parser.add_argument("--check", action="store_true", help="fail instead of writing")
    parser.add_argument("--live", action="store_true",
                        help="also require every loc to return 200 (post-publish check)")
    parser.add_argument("--quiet", action="store_true", help="print nothing on success")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root)
    path = os.path.join(root, SITEMAP_REL)
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8", newline="") as handle:
            text = handle.read().replace("\r\n", "\n")
    complete = history_is_complete(root)

    if args.check:
        problems = check(root, text, complete)
        if args.live:
            problems += live_problems(LOC_RE.findall(text))
        if problems:
            for problem in problems:
                print("sitemap: ERROR: %s" % problem, file=sys.stderr)
            return 1
        if not args.quiet:
            count = len(re.findall(r"<loc>", text))
            print("sitemap: OK (%d URLs, lastmod %s)" % (
                count, "from git history" if complete else "structure only, shallow clone"))
        return 0

    expected, lastmods, notes = build(root, text, complete)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(expected)
    if not args.quiet:
        for url in sorted(lastmods):
            print("sitemap: %s %s %s" % (lastmods[url], url.replace(BASE_URL, ""), notes[url]))
        print("sitemap: wrote %d URLs to %s" % (len(lastmods), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
