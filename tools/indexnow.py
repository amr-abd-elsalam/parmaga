#!/usr/bin/env python3
"""IndexNow: submits every sitemap loc to api.indexnow.org.

IndexNow is how Bing and Yandex hear about a page without an owner account.
Google does not use it; Google's route stays the sitemap, the robots Sitemap
line and lastmod.

The key lives in exactly one place: a 32-hex-character file at the web root
named `<key>.txt` whose content is the key itself, which is also the file
IndexNow fetches to prove the domain is ours. This tool finds that file, reads
the key from it, and refuses to submit if the file is not reachable at its own
URL — a submission whose keyLocation 404s is rejected by the API.

Routine use submits the pages that changed in the commit being published, not
the whole site: IndexNow asks for additions, changes, redirects and removals, and
a full rebroadcast on every publish teaches the endpoint to ignore us. A page
counts as changed when its diff carries a line other than the stylesheet hash, the
same rule sitemap lastmod uses — so a CSS restamp alone never resubmits a page.
sitemap.xml is never a change signal: it changes on every publish by construction.

    python3 tools/indexnow.py --dry-run    # print the payload, send nothing
    python3 tools/indexnow.py              # submit the pages changed in HEAD
    python3 tools/indexnow.py --all        # the whole sitemap, one deliberate batch
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import subprocess
import urllib.request

import build_sitemap

ENDPOINT = "https://api.indexnow.org/indexnow"
HOST = "parmaga.com"
KEY_RE = re.compile(r"^[0-9a-f]{32}$")
LOC_RE = re.compile(r"<loc>([^<]*)</loc>")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_key_file(root):
    """ملف المفتاح هو مصدره الوحيد: لا نسخة ثانية في الكود ولا في متغيّر بيئة."""
    candidates = []
    for name in sorted(os.listdir(root)):
        stem, ext = os.path.splitext(name)
        if ext == ".txt" and KEY_RE.match(stem) and os.path.isfile(os.path.join(root, name)):
            candidates.append((stem, os.path.join(root, name)))
    if not candidates:
        raise SystemExit("indexnow: ERROR: no <32-hex>.txt key file at the repository root")
    if len(candidates) > 1:
        raise SystemExit("indexnow: ERROR: more than one key file at the root: %s"
                         % ", ".join(name for name, _ in candidates))
    return candidates[0]


def read_key(name, path):
    with open(path, encoding="utf-8") as handle:
        content = handle.read().strip()
    if content != name:
        raise SystemExit("indexnow: ERROR: %s does not contain its own name" % path)
    return content


def sitemap_urls(root):
    path = os.path.join(root, "sitemap.xml")
    with open(path, encoding="utf-8") as handle:
        urls = LOC_RE.findall(handle.read())
    if not urls:
        raise SystemExit("indexnow: ERROR: sitemap.xml has no <loc> entries")
    return urls


def git(root, args):
    result = subprocess.run(["git"] + args, cwd=root, capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def changed_pages(root, rev_range):
    """عناوين الصفحات التي تغيّر محتواها في المدى، لا التي تغيّرت بصمتها وحدها."""
    names = git(root, ["diff", "--name-only", rev_range])
    if names is None:
        raise SystemExit("indexnow: ERROR: cannot read the diff for %s" % rev_range)
    urls = []
    for name in names.split():
        if not name.endswith("index.html") or name.startswith(("docs/", "tools/", "tests/")):
            continue
        diff = git(root, ["diff", "--unified=0", rev_range, "--", name]) or ""
        changed = [line for line in diff.splitlines()
                   if (line.startswith("+") or line.startswith("-"))
                   and not line.startswith(("+++", "---"))]
        if [line for line in changed if not build_sitemap.HASH_LINE.search(line)]:
            urls.append(build_sitemap.url_for(name))
    return sorted(set(urls))


def payload(key, urls):
    return {
        "host": HOST,
        "key": key,
        "keyLocation": "https://%s/%s.txt" % (HOST, key),
        "urlList": urls,
    }


def key_is_live(key, timeout=20):
    """الملف يجب أن يُخدَم على عنوانه بالمفتاح نفسه قبل أي إرسال."""
    url = "https://%s/%s.txt" % (HOST, key)
    try:
        with urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": "parmaga-indexnow"}), timeout=timeout) as response:
            body = response.read().decode("utf-8").strip()
            return response.status, body, body == key
    except urllib.error.HTTPError as error:
        return error.code, "", False
    except Exception as error:  # noqa: BLE001 - any transport failure means "not reachable"
        return None, str(error), False


def submit(body, timeout=30):
    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8",
                 "User-Agent": "parmaga-indexnow"},
        method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8", "replace")
    except Exception as error:  # noqa: BLE001 - report the failure, do not hide it
        return None, str(error)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Submit sitemap URLs to IndexNow.")
    parser.add_argument("root", nargs="?", default=REPO_ROOT, help="repository root")
    parser.add_argument("--dry-run", action="store_true", help="print the payload and send nothing")
    parser.add_argument("--all", action="store_true",
                        help="submit every sitemap loc: a deliberate one-off batch, not the routine")
    parser.add_argument("--range", default="HEAD^..HEAD",
                        help="git range to read changed pages from (default: the last commit)")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root)

    key_name, key_path = find_key_file(root)
    key = read_key(key_name, key_path)
    inventory = sitemap_urls(root)
    if args.all:
        urls = inventory
        print("indexnow: full batch over the sitemap, %d URLs" % len(urls))
    else:
        urls = changed_pages(root, args.range)
        print("indexnow: %s changed %d page(s)" % (args.range, len(urls)))
        if not urls:
            print("indexnow: nothing changed, nothing sent")
            return 0
    body = payload(key, urls)

    print("indexnow: key %s, %d URLs" % (key, len(urls)))
    if args.dry_run:
        print(json.dumps(body, ensure_ascii=False, indent=2))
        print("indexnow: dry run, nothing sent")
        return 0

    status, seen, matches = key_is_live(key)
    if not matches:
        print("indexnow: ERROR: key file is not live at https://%s/%s.txt (status=%s, body=%r)"
              % (HOST, key, status, seen[:80]), file=sys.stderr)
        print("indexnow: deploy the key file first, then submit", file=sys.stderr)
        return 2

    code, text = submit(body)
    print("indexnow: POST %s -> %s" % (ENDPOINT, code))
    print("indexnow: body: %s" % (text if text else "(empty)"))
    print("indexnow: a 200 or 202 is a submission receipt, not proof of indexing")
    return 0 if code in (200, 202) else 1


if __name__ == "__main__":
    sys.exit(main())
