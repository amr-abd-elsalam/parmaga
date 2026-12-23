#!/usr/bin/env python3
"""يضع U+200E قبل الأرقام التي ينعكس ترتيبها داخل نص عربي.

الشرطة بين رقمين («2-1») وعلامة النسبة بعد رقم («10%») تُرسمان معكوستين في
Chromium وWebKit معًا حين تقعان في نص اتجاهه rtl، لأن كل رقم يُعامل مقطعًا
مستقلًا فيُرتّب من اليمين. U+200E قبل الرقم يجعل التسلسل وحدة واحدة فيبقى
ترتيبه، ولا يظهر للقارئ ولا يتغيّر نص يُنسخ.

    python3 tools/fix_bidi_numbers.py --stdout page.svg
    python3 tools/fix_bidi_numbers.py --check page.svg
    python3 tools/fix_bidi_numbers.py --out-dir DIR page.svg
"""

import argparse
import os
import re
import sys

LRM = "\u200e"
TEXT_RE = re.compile(r"<text\b[^>]*>.*?</text>", re.S)
RTL = re.compile(r'direction="rtl"')
# رقم-شرطة-رقم، ورقم-نسبة. كلاهما مقيس معكوسًا في المحرّكين.
NUM = re.compile(r"(?<![\u200e\d])(\d+(?:-\d+)+|\d+%)")


TSpan_NUM = re.compile(r'<tspan\b[^>]*>\s*\u200e?(\d+(?:-\d+)+|\d+%)\s*</tspan>')


def fix_text_block(block):
    if not RTL.search(block):
        return block
    # الشكلان اليدويان يُطويان إلى الشكل الواحد: غلاف tspan حول الرقم وحده،
    # وتكرار U+200E. لا يبقى في المستودع إلا صيغة واحدة يعرفها القارئ.
    block = TSpan_NUM.sub(lambda m: m.group(1), block)
    block = re.sub('\u200e+', '\u200e', block)
    def repl(m):
        start = m.start()
        # لا نكرّر العلامة إن كانت موجودة قبل الرقم
        if start > 0 and block[start - 1] == LRM:
            return m.group(1)
        return LRM + m.group(1)
    # نعمل على النص داخل العنصر وحده، لا على السمات
    open_tag = re.match(r"<text\b[^>]*>", block).group(0)
    inner = block[len(open_tag):-len("</text>")]
    inner = NUM.sub(repl, inner)
    return open_tag + inner + "</text>"


def fix(source):
    return TEXT_RE.sub(lambda m: fix_text_block(m.group(0)), source)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Insert U+200E before reversed numbers in RTL SVG text.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stdout", action="store_true")
    parser.add_argument("--out-dir")
    args = parser.parse_args(argv)
    needs = 0
    for path in args.paths:
        with open(path, encoding="utf-8", newline="") as handle:
            source = handle.read()
        result = fix(source)
        changed = result != source
        needs += int(changed)
        if args.stdout:
            sys.stdout.write(result)
        elif args.check:
            if changed:
                print("needs fixing: %s" % path, file=sys.stderr)
        elif args.out_dir:
            os.makedirs(args.out_dir, exist_ok=True)
            with open(os.path.join(args.out_dir, os.path.basename(path)), "w", encoding="utf-8", newline="") as handle:
                handle.write(result)
        else:
            print("refusing to write in place; use --out-dir or --stdout", file=sys.stderr)
            return 2
    if args.check:
        return 1 if needs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
