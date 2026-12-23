#!/usr/bin/env python3
"""يضيف <title> و<desc> إلى صفحة SVG كأول عنصرين داخل <svg>.

لكل صفحة عنوانها أول بند في نصها ووصفها موضوعها، وكلاهما من بيانات الدرس
نفسها لا من اختراع. لا يغيّر الرسم: العنصران لا يُرسمان، والبوابة تقيس ذلك.
النص يُهرَّب XML، ونهايات الأسطر CRLF تبقى بايتًا (newline="").

    python3 tools/annotate_svg_title.py --title-file T --desc-file D --stdout page.svg
    python3 tools/annotate_svg_title.py --title-file T --desc-file D --out-dir DIR page.svg
    python3 tools/annotate_svg_title.py --check --title-file T --desc-file D page.svg
"""

import argparse
import os
import re
import sys

SVG_OPEN = re.compile(r"<svg\b[^>]*>", re.S)
FIRST_CHILD = re.compile(r"<svg\b[^>]*>\s*(<title\b[^>]*>.*?</title>)?\s*(<desc\b[^>]*>.*?</desc>)?", re.S)


def escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def clean(text):
    return " ".join(text.split())


def annotate(source, title, desc, indent="  "):
    newline = "\r\n" if "\r\n" in source else "\n"
    title, desc = clean(title), clean(desc)
    if not title:
        raise ValueError("empty title")
    m = SVG_OPEN.search(source)
    if m is None:
        raise ValueError("no <svg> element")
    rest = source[m.end():]
    # idempotent: an existing leading <title>/<desc> pair is replaced, not doubled
    fm = FIRST_CHILD.match(source, m.start())
    tail = source[fm.end():] if fm else rest
    if tail.startswith(newline):
        tail = tail[len(newline):]
    block = (newline + indent + "<title>%s</title>" % escape(title)
             + newline + indent + "<desc>%s</desc>" % escape(desc))
    head = source[:m.end()]
    if not head.endswith(newline):
        head = head
    return head + block + (newline + tail if tail else newline)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Add <title> and <desc> to page SVGs.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--title", required=True)
    parser.add_argument("--desc", required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stdout", action="store_true")
    parser.add_argument("--out-dir")
    args = parser.parse_args(argv)
    needs = 0
    for path in args.paths:
        with open(path, encoding="utf-8", newline="") as handle:
            source = handle.read()
        result = annotate(source, args.title, args.desc)
        changed = result != source
        needs += int(changed)
        if args.stdout:
            sys.stdout.write(result)
        elif args.check:
            if changed:
                print("needs annotating: %s" % path, file=sys.stderr)
        elif args.out_dir:
            os.makedirs(args.out_dir, exist_ok=True)
            with open(os.path.join(args.out_dir, os.path.basename(path)), "w",
                      encoding="utf-8", newline="") as handle:
                handle.write(result)
        else:
            print("refusing to write in place; use --out-dir or --stdout", file=sys.stderr)
            return 2
    if args.check:
        return 1 if needs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
