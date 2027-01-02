#!/usr/bin/env python3
"""重新生成首页「下载合订本 PDF」所指向的 PDF：

    pdf/cs0502-review-book.pdf          含配图全 16 讲合订本

用法（在任意目录执行均可）：
    python3 assets/build_pdfs.py

说明：本脚本会先调用 build_print_all.py 刷新 print-all.html，再用本机 Chrome / Chromium
无头模式打印 PDF。Chrome 路径可用环境变量 CHROME 指定。
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "pdf"
BOOK_PDF = PDF_DIR / "cs0502-review-book.pdf"

CHROME_CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Network/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if not c:
            continue
        if os.path.sep in c:
            if Path(c).exists():
                return c
        elif shutil.which(c):
            return c
    raise SystemExit("找不到 Chrome / Chromium，请用环境变量 CHROME 指定可执行文件路径")


def print_pdf(chrome, html_path, out_pdf, wait_ms):
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--virtual-time-budget=%d" % wait_ms,
        "--print-to-pdf=%s" % out_pdf,
        "--no-pdf-header-footer",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    chrome = find_chrome()
    PDF_DIR.mkdir(exist_ok=True)

    # 1. 刷新合订本 HTML
    subprocess.check_call([sys.executable, str(ROOT / "assets" / "build_print_all.py")])

    # 2. 含配图版
    print_pdf(chrome, ROOT / "print-all.html", BOOK_PDF, 25000)

    # 3. 加运行页眉（章节名）与页脚（页码）
    stamp_py = Path("/Users/yuanxy/opt/anaconda3/envs/ppt-master/bin/python")
    stamp_script = ROOT / "assets" / "stamp_book.py"
    if stamp_py.exists() and stamp_script.exists():
        subprocess.check_call([str(stamp_py), str(stamp_script), str(BOOK_PDF)])
    else:
        print("未找到可用的 PyMuPDF 环境，跳过页眉页脚")

    print("已生成 %s（%.1f MB）" % (BOOK_PDF.relative_to(ROOT), BOOK_PDF.stat().st_size / 1048576))


if __name__ == "__main__":
    main()