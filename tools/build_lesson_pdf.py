#!/usr/bin/env python3
"""يولّد ملف PDF لكل درس من صفحته المبنية نفسها.

الصفحة تُطبع بورقة الطباعة نفسها التي يحصل عليها الطالب من المتصفح: كتلة
الطباعة المجمّدة تُخفي الواجهة، فيخرج الدرس شرائحه وحدها. والملف يُكتب في
assets/pdf/ باسم الدرس، فتربطه الصفحة مباشرة ويستطيع الطالب تنزيله.

طلبات الصوت تُقطع بـ204: الطباعة لا تحتاجها، وانتظارها يجعل كروم لا ينهي
الطباعة أبدًا.

الاستعمال: python3 tools/build_lesson_pdf.py <repository-root> [--serve-port N] [--only lesson-01]
"""
import http.server
import os
import subprocess
import sys
import threading

COURSE = "programming-ai-baccalaureate-2"
TERM = "term-1"
LESSONS = {"chapter-01": 4, "chapter-02": 3, "chapter-03": 3, "chapter-04": 4}
CHROME = "google-chrome"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if "/audio/" in self.path:
            self.send_response(204)
            self.end_headers()
            return
        return super().do_GET()

    def do_HEAD(self):
        if "/audio/" in self.path:
            self.send_response(204)
            self.end_headers()
            return
        return super().do_HEAD()


def lesson_paths():
    for chapter, count in LESSONS.items():
        for n in range(1, count + 1):
            yield chapter, "lesson-%02d" % n


def main(argv):
    root = os.path.abspath(argv[1] if len(argv) > 1 else ".")
    port = int(argv[argv.index("--serve-port") + 1]) if "--serve-port" in argv else 8099
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    out_dir = os.path.join(root, "assets", "pdf")
    os.makedirs(out_dir, exist_ok=True)
    handler = lambda *a, **k: Handler(*a, directory=root, **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        for chapter, lesson in lesson_paths():
            if only and lesson != only:
                continue
            url = "http://127.0.0.1:%d/courses/%s/%s/%s/%s/" % (port, COURSE, TERM, chapter, lesson)
            out = os.path.join(out_dir, "%s-%s.pdf" % (chapter, lesson))
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox",
                            "--no-pdf-header-footer",
                            "--virtual-time-budget=15000",
                            "--run-all-compositor-stages-before-draw",
                            "--print-to-pdf=" + out, url],
                           check=True, capture_output=True, timeout=180)
            print("pdf: %s %d bytes" % (lesson, os.path.getsize(out)))
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
