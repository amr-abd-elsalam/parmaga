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

    python3 tools/indexnow.py --dry-run    # print the payload, send nothing
    python3 tools/indexnow.py              # submit the 22 URLs
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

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
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root)

    key_name, key_path = find_key_file(root)
    key = read_key(key_name, key_path)
    urls = sitemap_urls(root)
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
    return 0 if code in (200, 202) else 1


if __name__ == "__main__":
    sys.exit(main())
