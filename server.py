#!/usr/bin/env python3
"""Local HTTP server for the MovieBox App website."""

import http.server
import json
import os
import re
import socketserver
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8080"))


def collect_searchable_pages():
    """Index all local HTML pages by path, title, and plain-text excerpt."""
    pages = []
    for dirpath, _, filenames in os.walk(ROOT):
        if "index.html" not in filenames:
            continue
        full = os.path.join(dirpath, "index.html")
        rel_dir = os.path.relpath(dirpath, ROOT)
        route = "/" if rel_dir == "." else f"/{rel_dir}/"
        html_text = open(full, encoding="utf-8", errors="replace").read()
        title_m = re.search(r"<title>(.*?)</title>", html_text, re.S | re.I)
        title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else route
        desc_m = re.search(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']',
            html_text,
            re.I,
        )
        desc = desc_m.group(1) if desc_m else ""
        body_m = re.search(r"<main\b[^>]*>(.*?)</main>", html_text, re.S | re.I)
        body_text = re.sub(r"<[^>]+>", " ", body_m.group(1) if body_m else html_text)
        body_text = re.sub(r"\s+", " ", body_text).strip()
        pages.append({"route": route, "title": title, "desc": desc, "text": body_text})
    return pages


PAGES_INDEX = collect_searchable_pages()


class MovieBoxHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static pages with clean URLs, search results, and form handling."""

    protocol_version = "HTTP/1.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        path = urllib.parse.urlparse(self.path).path
        if path.startswith(("/assets/", "/wp-content/")):
            self.send_header("Cache-Control", "public, max-age=3600")
        elif path.endswith(("/", ".html")) or path == "":
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)

        if parsed.path in ("/", "") and "s" in query:
            self.serve_search(query["s"][0])
            return

        clean_path = urllib.parse.unquote(parsed.path)
        if clean_path == "/moviebox-apk" or clean_path.startswith("/moviebox-apk/"):
            clean_path = clean_path[len("/moviebox-apk"):] or "/"
            self.path = clean_path + (f"?{parsed.query}" if parsed.query else "")
        fs_target = os.path.join(ROOT, clean_path.lstrip("/"))
        if os.path.isdir(fs_target) and not clean_path.endswith("/"):
            index_inside = os.path.join(fs_target, "index.html")
            if os.path.exists(index_inside):
                self.path = clean_path + "/"
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        _ = self.rfile.read(length) if length > 0 else b""

        if parsed.path == "/wp-admin/admin-ajax.php":
            payload = json.dumps({
                "success": True,
                "html": '<div class="kadence-blocks-form-message kadence-blocks-form-success">Submission Success, Thanks for getting in touch!</div>',
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_response(200)
        self.end_headers()

    def serve_search(self, term):
        q = term.strip().lower()
        matches = []
        for p in PAGES_INDEX:
            hay = (p["title"] + " " + p["desc"] + " " + p["text"]).lower()
            if not q or q in hay:
                matches.append(p)

        items_html = "".join(
            f'<li style="margin-bottom:18px;padding:18px;border:1px solid rgba(2,89,255,0.16);border-radius:12px;background:rgba(255,255,255,0.86);box-shadow:0 8px 24px rgba(2,89,255,0.08);">'
            f'<a href="{m["route"]}" style="font-size:1.15rem;font-weight:700;color:#0259ff;text-decoration:none;">{m["title"]}</a>'
            f'<p style="margin:6px 0 0;color:#1e293b;font-size:0.95rem;">{m["desc"] or m["text"][:180] + "..."}</p>'
            f"</li>"
            for m in matches
        ) or '<p style="color:#1e293b;">No matching pages found.</p>'

        html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" type="image/svg+xml" href="/assets/logo-icon.svg" />
<title>Search Results for "{term}" - Moviebox Apk</title>
<style>
body{{margin:0;min-height:100vh;font-family:system-ui,-apple-system,sans-serif;background:linear-gradient(180deg,#d9ffe6 0%,#f0feff 48%,#d0f0ff 100%) fixed;color:#0b1526;}}
.wrap{{max-width:840px;margin:48px auto;padding:0 20px;}}
a.back{{color:#0259ff;font-weight:600;text-decoration:none;font-size:0.95rem;}}
ul{{list-style:none;padding:0;margin-top:24px;}}
</style>
</head>
<body>
<div class="wrap">
<a class="back" href="/">&larr; Back to Moviebox Apk</a>
<h1 style="margin-top:16px;color:#0b1526;">Search Results for: {term}</h1>
<p style="color:#475569;">Found {len(matches)} result(s)</p>
<ul>{items_html}</ul>
</div>
</body>
</html>"""
        body = html_doc.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    with ReusableTCPServer(("127.0.0.1", PORT), MovieBoxHandler) as httpd:
        print(f"Serving MovieBox App at http://localhost:{PORT}/", flush=True)
        httpd.serve_forever()
