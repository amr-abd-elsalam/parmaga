"""فحص بنية JSON-LD على كل صفحة: تُحلَّل، وإحالاتها تُحلّ، وأنواعها كما تُتوقع.

الغرض سدّ باب الانحراف: كل كتلة تُقرأ كما تُنشر (بعد `dateModified`)، ويُتحقّق
من ثلاثة أشياء لا يعرفها اختبار المقارنة بالملف: أن الإحالة `@id` تُحلّ داخل
الصفحة أو إلى صفحة قائمة على القرص، وأن أنواع العقد في كل نوع صفحة هي
المتوقعة، وأن `dateModified` موجود على الصفحة وعلى مورد الدرس.

الاستخدام: python3 tools/check_schema.py [root] [--quiet]
الخروج 1 عند أول مشكلة مسجَّلة، مع سردها كلها.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_sitemap  # noqa: E402
import publish_lesson  # noqa: E402

BLOCK_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

EXPECTED = {
    "home": {"WebSite", "EducationalOrganization", "Person", "WebPage", "Course",
             "Organization"},
    "course": {"Course", "BreadcrumbList", "WebPage", "WebSite", "EducationalOrganization",
               "Person", "Organization"},
    "term": {"CollectionPage", "BreadcrumbList", "WebSite", "EducationalOrganization",
             "Person", "Course", "Organization"},
    "chapter": {"CollectionPage", "BreadcrumbList", "WebSite", "EducationalOrganization",
                "Person", "Course", "Syllabus", "Organization"},
    "lesson": {"LearningResource", "BreadcrumbList", "WebPage", "Course",
               "WebSite", "EducationalOrganization", "Person", "Syllabus", "Organization"},
    "terms": {"WebPage", "BreadcrumbList", "WebSite", "EducationalOrganization", "Person",
              "Organization"},
}


def page_kind(url):
    if url == "/":
        return "home"
    if url == "/terms/":
        return "terms"
    if "/lesson-" in url:
        return "lesson"
    if re.search(r"/chapter-\d+/$", url):
        return "chapter"
    if re.search(r"/term-\d+/$", url):
        return "term"
    return "course"


def types_of(node):
    kind = node.get("@type")
    return set(kind) if isinstance(kind, list) else {kind}


def collect_refs(value, found):
    if isinstance(value, dict):
        if set(value) == {"@id"}:
            found.add(value["@id"])
        for item in value.values():
            collect_refs(item, found)
    elif isinstance(value, list):
        for item in value:
            collect_refs(item, found)


def canonical_course():
    """عقدة المقرر الكاملة من كتل النشر، وهي المرجع الذي تُقاس عليه النسخ المصغّرة."""
    fullest = None
    for _url, blocks in publish_lesson.schema_blocks().items():
        for node in blocks[0].get("@graph", []):
            if node.get("@type") != "Course":
                continue
            if fullest is None or len(node) > len(fullest):
                fullest = node
    return fullest


def check_page(root, rel, known_urls, canonical=None):
    """مشكلات صفحة واحدة، كنص."""
    problems = []
    path = os.path.join(root, rel)
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    url = build_sitemap.url_for(rel).replace(build_sitemap.BASE_URL, "")
    blocks = BLOCK_RE.findall(text)
    if len(blocks) != 1:
        problems.append("%s: %d JSON-LD blocks, expected 1" % (url, len(blocks)))
        return problems
    try:
        block = json.loads(blocks[0].replace("<\\/", "</"))
    except json.JSONDecodeError as error:
        problems.append("%s: JSON-LD does not parse (%s)" % (url, error))
        return problems
    if block.get("@context") != "https://schema.org":
        problems.append("%s: @context is not https://schema.org" % url)
    graph = block.get("@graph")
    if not isinstance(graph, list) or not graph:
        problems.append("%s: no @graph" % url)
        return problems

    kinds = set()
    for node in graph:
        if "@context" in node:
            problems.append("%s: a node carries its own @context" % url)
        kinds |= types_of(node)

    expected = EXPECTED[page_kind(url)]
    if kinds != expected:
        problems.append("%s: node types %s, expected %s"
                        % (url, sorted(kinds), sorted(expected)))

    defined = {node["@id"] for node in graph if "@id" in node}
    referenced = set()
    collect_refs(graph, referenced)
    for ref in sorted(referenced - defined):
        base = ref.split("#")[0]
        if base.replace(build_sitemap.BASE_URL, "") not in known_urls:
            problems.append("%s: @id %s is neither defined here nor a page on disk" % (url, ref))

    dated = [node for node in graph
             if types_of(node) & {"WebPage", "CollectionPage", "Article"}]
    for node in dated:
        if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$", str(node.get("dateModified", ""))):
            problems.append("%s: %s has no ISO dateModified"
                            % (url, node.get("@type")))
        if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$", str(node.get("datePublished", ""))):
            problems.append("%s: %s has no ISO datePublished"
                            % (url, node.get("@type")))
        elif str(node["datePublished"]) > str(node["dateModified"]):
            problems.append("%s: %s datePublished is after dateModified"
                            % (url, node.get("@type")))

    # النسخة المصغّرة من المقرر تُقارن بالكامل حقلًا بحقل، لا بوجود @id فقط:
    # خطر الانحراف أن تعيش جملة الوصف في عشرين مستندًا بألفاظ مختلفة.
    for node in graph:
        if node.get("@type") != "Course" or canonical is None:
            continue
        if node.get("@id") != canonical.get("@id"):
            problems.append("%s: Course @id is not the canonical one" % url)
            continue
        for field, value in node.items():
            if field in ("dateModified", "datePublished"):
                continue
            if field not in canonical:
                problems.append("%s: Course stub carries %s the canonical node does not"
                                % (url, field))
            elif canonical[field] != value:
                problems.append("%s: Course stub %s differs from the canonical node"
                                % (url, field))

    # وصف المقرر يُحسب من عدد ما نُشر؛ فحارسٌ يقرأه من الملف يقارنه بالحساب.
    computed = publish_lesson.course_description()
    for node in graph:
        if node.get("@type") == "Course" and node.get("description") != computed:
            problems.append("%s: Course description is not the computed one" % url)

    lessons = [node for node in graph if "LearningResource" in types_of(node)]
    for node in lessons:
        if isinstance(node.get("isPartOf"), dict):
            problems.append("%s: lesson isPartOf must list its unit and the course" % url)
        elif not isinstance(node.get("isPartOf"), list) or len(node["isPartOf"]) != 2:
            problems.append("%s: lesson isPartOf must list its unit and the course" % url)
    return problems


def check(root):
    rels = build_sitemap.pages_on_disk(root)
    known_urls = {build_sitemap.url_for(rel).replace(build_sitemap.BASE_URL, "") for rel in rels}
    problems = []
    canonical = canonical_course()
    for rel in rels:
        problems.extend(check_page(root, rel, known_urls, canonical))
    return problems, len(rels)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check JSON-LD structure on every page.")
    parser.add_argument("root", nargs="?", default=publish_lesson.REPO_ROOT)
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)
    problems, count = check(os.path.abspath(args.root))
    if problems:
        for problem in problems:
            print(problem)
        print("schema: %d problems over %d pages" % (len(problems), count))
        return 1
    if not args.quiet:
        print("schema: OK (%d pages)" % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
