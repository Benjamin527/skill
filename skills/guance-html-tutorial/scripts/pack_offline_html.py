#!/usr/bin/env python3
"""
Pack a Guance customer HTML tutorial into a 100% offline single-file HTML
with compressed WebP Base64 images and automated QA checks.

Usage:
  python3 pack_offline_html.py \
    --src tutorial-src.html \
    --img-dir ./assets \
    --out ./output-tutorial.html \
    --allow-url "https://www.guance.com/learn/articles/logs-monitoring"
"""

import argparse
import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile

FORBIDDEN_INTERNAL_TERMS = [
    "docs-page-generator",
    "guance-customer-tutorial",
    "guance-html-tutorial",
    "Skill",
    "内部参考",
    "原文档痛点",
    "AI 生成",
    "WorkBuddy",
]


def compress_to_webp(src_img: str, dst_webp: str, max_width: int, quality: int) -> None:
    cwebp = shutil.which("cwebp")
    if not cwebp:
        raise RuntimeError("未找到 cwebp，请先安装 webp（brew install webp）或改用原图打包。")

    width = None
    sips = shutil.which("sips")
    if sips:
        out = subprocess.check_output([sips, "-g", "pixelWidth", src_img], text=True)
        m = re.search(r"pixelWidth:\s*(\d+)", out)
        if m:
            width = int(m.group(1))

    cmd = [cwebp, "-quiet", "-q", str(quality), "-sharp_yuv"]
    if width and width > max_width:
        cmd += ["-resize", str(max_width), "0"]
    cmd += [src_img, "-o", dst_webp]
    subprocess.run(cmd, check=True)


def run_qa(html: str, allow_urls: list[str]) -> dict:
    errors = []

    # 1. Unresolved image tokens
    leftover = re.findall(r"\{\{IMG:[^}]+\}\}", html)
    if leftover:
        errors.append(f"存在未替换的图片占位符: {leftover}")

    # 2. Forbidden internal/AI traces
    for term in FORBIDDEN_INTERNAL_TERMS:
        if term in html:
            errors.append(f"检测到内部/AI 制作痕迹词: {term}")

    # 3. External URLs audit
    allowed_prefixes = ["http://www.w3.org/2000/svg"] + allow_urls
    urls = re.findall(r'https?://[^\s"<>]+', html)
    unexpected = [u for u in urls if not any(u.startswith(p) for p in allowed_prefixes)]
    if unexpected:
        errors.append(f"检测到未授权外链（可能破坏离线可用性）: {unexpected[:10]}")

    # 4. All <img> tags must be inline data URIs
    img_srcs = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', html)
    non_inline = [s[:60] for s in img_srcs if not s.startswith("data:image/")]
    if non_inline:
        errors.append(f"存在未内嵌的图片 src: {non_inline}")

    # 5. JavaScript syntax & innerHTML audit (if node is available)
    script_matches = re.findall(r"<script>\s*([\s\S]*?)\s*</script>", html)
    node = shutil.which("node")
    checked_ids = 0
    for idx, js in enumerate(script_matches):
        js_no_comments = re.sub(r"//.*$", "", js, flags=re.M)
        js_no_comments = re.sub(r"/\*[\s\S]*?\*/", "", js_no_comments)
        if "innerHTML" in js_no_comments or "outerHTML" in js_no_comments:
            errors.append(f"第 {idx + 1} 段 <script> 代码中存在 innerHTML/outerHTML，请改为安全的 DOM textContent 构建。")

        if node:
            res = subprocess.run(
                [node, "-e", "const fs=require('fs'); new Function(fs.readFileSync(0,'utf8'));"],
                input=js,
                text=True,
                capture_output=True,
            )
            if res.returncode != 0:
                errors.append(f"第 {idx + 1} 段 <script> JS 语法错误: {res.stderr.strip()}")

        get_ids = sorted(set(re.findall(r"""getElementById\(['"]([^'"]+)['"]\)""", js)))
        checked_ids += len(get_ids)
        missing_ids = [i for i in get_ids if f'id="{i}"' not in html]
        if missing_ids:
            errors.append(f"JS 引用的 DOM ID 不存在: {missing_ids}")

    copy_ids = sorted(set(re.findall(r'data-copy="([^"]+)"', html)))
    missing_copy = [i for i in copy_ids if f'id="{i}"' not in html]
    if missing_copy:
        errors.append(f"data-copy 目标 ID 不存在: {missing_copy}")

    if errors:
        raise RuntimeError("QA 质检未通过:\n- " + "\n- ".join(errors))

    return {
        "embedded_images": len(img_srcs),
        "allowed_external_urls": len(urls),
        "checked_dom_ids": checked_ids,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack offline Guance customer HTML tutorial with WebP Base64 & QA")
    parser.add_argument("--src", required=True, help="Source HTML file containing {{IMG:name}} tokens")
    parser.add_argument("--img-dir", required=True, help="Directory of PNG/JPG/WebP screenshots")
    parser.add_argument("--out", required=True, help="Output offline HTML path")
    parser.add_argument("--max-width", type=int, default=1440, help="Max image width in px (default: 1440)")
    parser.add_argument("--quality", type=int, default=88, help="WebP quality 1-100 (default: 88)")
    parser.add_argument("--allow-url", action="append", default=[], help="Allowed external reference URL prefix (repeatable)")
    args = parser.parse_args()

    with open(args.src, encoding="utf-8") as f:
        html = f.read()

    tokens = sorted(set(re.findall(r"\{\{IMG:([^}]+)\}\}", html)))
    with tempfile.TemporaryDirectory() as tmpdir:
        for key in tokens:
            candidates = [
                os.path.join(args.img_dir, key + ext)
                for ext in (".png", ".webp", ".jpg", ".jpeg")
            ]
            found = next((p for p in candidates if os.path.isfile(p)), None)
            if not found:
                raise FileNotFoundError(f"找不到图片素材 {{{{IMG:{key}}}}}，已检查: {candidates}")

            if found.lower().endswith(".webp"):
                webp_path = found
            else:
                webp_path = os.path.join(tmpdir, key + ".webp")
                compress_to_webp(found, webp_path, args.max_width, args.quality)

            with open(webp_path, "rb") as imgf:
                b64 = base64.b64encode(imgf.read()).decode("ascii")
            html = html.replace("{{IMG:" + key + "}}", "data:image/webp;base64," + b64)

    stats = run_qa(html, args.allow_url)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)

    size_kb = os.path.getsize(args.out) / 1024
    print(f"OK! Output: {args.out} ({size_kb:.1f} KB) | Stats: {stats}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
