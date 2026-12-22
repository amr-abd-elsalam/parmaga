#!/usr/bin/env python3
"""يجعل كل سطر عربي في صفحة SVG عنصر <text> مستقلًّا بمكانه الصريح.

سبب الوجود: صفحات الدروس تُخدَم كصور (`<img src="page-00N.svg">`)، والخط العربي
فيها مكتوب عنصر <text> واحد لكل فقرة، بداخله عدة <tspan> فيها dy. WebKit على iOS
يعيد تطبيق خوارزمية الاتجاه على المجموعة كلها فيقلب ترتيب الأسطر ويُخرج أول سطر
عن الإطار. الفصل إلى عنصر لكل سطر يُلغي ذلك: كل عنصر يجري عليه الاتجاه وحده.

التحويل لا يمسّ الشكل: كل سطر يحتفظ بنصه وسماته الموروثة (الخط والحجم والوزن
واللون والاتجاه والمحاذاة)، ويأخذ x من الـtspan إن وُجد و y = y الأب + مجموع dy
حتى ذلك السطر. والتنسيقات الداخلية (غامق داخل السطر) تبقى <tspan> داخل سطرها.

    python3 tools/normalize_rtl_svg.py --check  assets/.../page-002.svg
    python3 tools/normalize_rtl_svg.py --stdout assets/.../page-002.svg
    python3 tools/normalize_rtl_svg.py --out-dir /tmp/norm assets/.../*.svg
"""

import argparse
import os
import re
import sys

TEXT_RE = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
TSPAN_RE = re.compile(r"<tspan\b([^>]*)>(.*?)</tspan>", re.S)
ATTR_RE = re.compile(r'([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*"([^"]*)"')
RTL_RE = re.compile(r"[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def parse_attrs(raw):
    return ATTR_RE.findall(raw)


def attrs_to_text(pairs):
    return "".join(' %s="%s"' % (name, value) for name, value in pairs)


def get(pairs, name, default=None):
    for key, value in pairs:
        if key == name:
            return value
    return default


def number(value, default=0.0):
    if value is None:
        return default
    found = NUM_RE.search(value)
    return float(found.group(0)) if found else default


def format_number(value):
    text = ("%.3f" % value).rstrip("0").rstrip(".")
    return text if text not in ("", "-0") else "0"


def top_level_tspans(body):
    """tspans في المستوى الأول فقط، بحدودها الصحيحة وسط tspan متشعّبة."""
    found, stack, start = [], [], None
    for match in re.finditer(r"<tspan\b[^>]*>|</tspan>", body):
        token = match.group(0)
        if token == "</tspan>":
            if not stack:
                continue
            stack.pop()
            if not stack and start is not None:
                found.append((start[0], body[start[1]:match.start()]))
                start = None
            continue
        if not stack:
            start = (token, match.end())
        stack.append(token)
    return found


def split_text(match, indent, newline="\n"):
    """(نص بديل أو None) — سطر لكل <text>، والجمل على السطر نفسه تبقى معًا.

    tspan بلا dy ليس سطرًا جديدًا بل جزء من السطر الجاري (مثل «التوقيع:» ثم
    «حتى بعد الحفظ»)؛ فصله يقطع الجملة ويغيّر الشكل. الفصل يقع عند tspan يحمل dy.
    """
    raw_attrs, body = match.group(1), match.group(2)
    parent = parse_attrs(raw_attrs)
    if get(parent, "direction") != "rtl" and not RTL_RE.search(re.sub(r"<[^>]+>", "", body)):
        return None
    spans = top_level_tspans(body)
    if len(spans) < 2:
        return None

    base_y = number(get(parent, "y"))
    base_x = get(parent, "x")
    anchor = get(parent, "text-anchor", "start")

    lines = []          # [(y, x, [inner html...])]
    running = 0.0
    for token, inner in spans:
        attrs = parse_attrs(token[len("<tspan"):-1])
        dy = get(attrs, "dy")
        starts_line = dy is not None or not lines
        if starts_line:
            if dy is not None:
                running += number(dy)
            lines.append([base_y + running, get(attrs, "x", base_x), []])
        lines[-1][2].append((token, inner))

    if len(lines) < 2:
        return None

    out = []
    for y, x, parts in lines:
        own = [(name, value) for name, value in parent
               if name not in ("x", "y", "dy", "dx")]
        own.append(("x", x if x is not None else "0"))
        own.append(("y", format_number(y)))
        if not get(parent, "text-anchor"):
            own.append(("text-anchor", anchor))
        rendered = []
        for index, (token, content) in enumerate(parts):
            if index == 0:
                # أول جزء في السطر: مكانه صار على <text> نفسه، فـdy/dx هنا
                # يزيحه مرتين. يُسقطان ويبقى النص كما هو.
                attrs = [(n, v) for n, v in parse_attrs(token[len("<tspan"):-1])
                         if n not in ("dy", "dx")]
                token = "<tspan%s>" % attrs_to_text(attrs) if attrs else "<tspan>"
            rendered.append(token + content + "</tspan>")
        inner = "".join(rendered)
        out.append("%s<text%s>%s</text>" % (indent, attrs_to_text(own), inner))
    return newline.join(out)


def normalize(source, indent="  "):
    newline = "\r\n" if "\r\n" in source else "\n"
    def replace(match):
        block = split_text(match, indent, newline)
        return block if block is not None else match.group(0)
    return TEXT_RE.sub(replace, source)


def main(argv=None):
    parser = argparse.ArgumentParser(description="One <text> per RTL line in page SVGs.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--check", action="store_true", help="exit 1 if a file needs normalising")
    parser.add_argument("--stdout", action="store_true", help="print one file to stdout")
    parser.add_argument("--out-dir", help="write normalised copies here, sources untouched")
    parser.add_argument("--indent", default="  ")
    args = parser.parse_args(argv)

    needs = 0
    for path in args.paths:
        # newline="" في القراءة والكتابة: نهايات الأسطر تبقى كما هي بايتًا،
        # وSVG في هذا المستودع لا يخضع للتحويل التلقائي (*.svg -text).
        with open(path, encoding="utf-8", newline="") as handle:
            source = handle.read()
        result = normalize(source, args.indent)
        changed = result != source
        needs += int(changed)
        if args.stdout:
            sys.stdout.write(result)
        elif args.check:
            if changed:
                print("needs normalising: %s" % path, file=sys.stderr)
        elif args.out_dir:
            target = os.path.join(args.out_dir, os.path.basename(path))
            os.makedirs(args.out_dir, exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="") as handle:
                handle.write(result)
        else:
            print("refusing to write in place; use --out-dir or --stdout", file=sys.stderr)
            return 2
    if args.check:
        return 1 if needs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
