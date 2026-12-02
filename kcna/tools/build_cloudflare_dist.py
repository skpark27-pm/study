#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Builds static distribution directory `dist/` tailored for Cloudflare Pages / Workers Static Assets
so the portal works at both root (`/`) and subpath (`https://study.askpapa.net/kcna/`).
"""

import os
import shutil

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_DIR = os.path.join(BASE_DIR, "dist")
KCNA_DIR = os.path.join(DIST_DIR, "kcna")

ROOT_FILES = [
    "index.html",
    "portal.css",
    "portal.js",
    "portal-docs-data.js",
]

ROOT_DIRS = [
    "assets",
    "cbt-app",
]

STUDY_HUB_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Askpapa Study Hub | IT &amp; Cloud Certifications</title>
  <meta http-equiv="refresh" content="0; url=./kcna/">
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, 'Noto Sans KR', sans-serif; display: grid; place-items: center; min-height: 100vh; margin: 0; background: #f8fafc; color: #0f172a; }
    .card { background: #fff; padding: 2rem 2.5rem; border-radius: 14px; border: 1px solid #e2e8f0; box-shadow: 0 10px 25px rgba(15,23,42,.08); max-width: 480px; text-align: center; }
    a { display: inline-block; margin-top: 1rem; padding: 0.75rem 1.4rem; background: #326ce5; color: #fff; text-decoration: none; border-radius: 8px; font-weight: 700; }
  </style>
</head>
<body>
  <main class="card">
    <h1>🎓 study.askpapa.net</h1>
    <p>Kubernetes &amp; Cloud Native (CKA · KCNA) 학습 포털로 이동 중입니다.</p>
    <a href="./kcna/">☸️ CKA &amp; KCNA 포털 바로 열기 →</a>
  </main>
</body>
</html>
"""


def main():
    if os.path.exists(DIST_DIR):
        shutil.rmtree(DIST_DIR)
    os.makedirs(KCNA_DIR, exist_ok=True)

    for fname in ROOT_FILES:
        src = os.path.join(BASE_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(KCNA_DIR, fname))

    for dname in ROOT_DIRS:
        src_dir = os.path.join(BASE_DIR, dname)
        if os.path.exists(src_dir):
            shutil.copytree(src_dir, os.path.join(KCNA_DIR, dname))

    with open(os.path.join(DIST_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(STUDY_HUB_HTML)

    print(f"Cloudflare static dist built cleanly at: {DIST_DIR}")
    print(f"Subpath portal ready at: {KCNA_DIR}/index.html")


if __name__ == "__main__":
    main()
