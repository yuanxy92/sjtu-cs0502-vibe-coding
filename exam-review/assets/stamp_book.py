#!/usr/bin/env python3
"""给复习合订本 PDF 加运行页眉（当前章节名）与页脚（页码）。

用法：python3 assets/stamp_book.py pdf/cs0502-review-book.pdf
需在装有 PyMuPDF 的 Python 环境运行（build_pdfs.py 会自动调用）。
"""
import os
import re
import sys

import pymupdf

FONT_FILE = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
ACCENT = (0.06, 0.42, 0.44)
GRAY = (0.42, 0.45, 0.49)
LINE = (0.78, 0.81, 0.84)


def find_chapters(doc):
    chapters = []
    for i, page in enumerate(doc, 1):
        lines = [x.strip() for x in page.get_text().split("\n") if x.strip()]
        for j, line in enumerate(lines):
            m = re.match(r"第\s*(\d+)\s*讲\s*·\s*(.+)$", line)
            if m and j + 1 < len(lines):
                num, group, title = m.group(1), m.group(2).strip(), lines[j + 1].strip()
                # 排除目录里可能出现的「第 00 讲 · 计算机导论」之类条目：其后一行应为课件行或短标题
                if "Slide" in title or "重点" in title:
                    continue
                chapters.append((i, num, title))
                break
    return chapters


def main(pdf_path):
    pdf_path = os.path.abspath(pdf_path)
    doc = pymupdf.open(pdf_path)
    total = doc.page_count
    chapters = find_chapters(doc)
    font = pymupdf.Font(fontfile=FONT_FILE) if os.path.exists(FONT_FILE) else None
    fk = {"fontname": "cjk", "fontfile": FONT_FILE} if font else {"fontname": "china-s"}

    def text_w(s, fs):
        return font.text_length(s, fontsize=fs) if font else len(s) * fs * 0.9

    for pno, page in enumerate(doc, 1):
        W, H = page.rect.width, page.rect.height
        margin = 34.0
        # 当前页章节：上一章 + 本页新开始的章（跨章页用箭头连接）
        before = [c for c in chapters if c[0] < pno]
        starting = [c for c in chapters if c[0] == pno]
        if pno == 1:
            head = "期末复习重点 · 合订本"
        elif starting:
            seq = []
            if before:
                seq.append(before[-1])
            seq.extend(starting)
            # 去重
            seen = []
            for c in seq:
                if c[1] not in [x[1] for x in seen]:
                    seen.append(c)
            head = "  →  ".join("第 %s 讲 · %s" % (c[1], c[2]) for c in seen)
        elif before:
            c = before[-1]
            head = "第 %s 讲 · %s" % (c[1], c[2])
        else:
            head = ""

        fs = 7.6
        base = 22.0
        if head:
            page.draw_rect(pymupdf.Rect(margin, 13.5, margin + 2.4, 24.0), color=None, fill=ACCENT)
            page.insert_text((margin + 5.0, base), head, fontsize=fs, color=ACCENT, **fk)
        right = "计算机科学导论 2026 Fall · 期末复习重点"
        page.insert_text(
            (W - margin - text_w(right, 6.6), base), right, fontsize=6.6, color=GRAY, **fk
        )
        page.draw_line((margin, 28.0), (W - margin, 28.0), color=LINE, width=0.5)

        # 页脚
        fb = H - 20.0
        left = "计算机科学导论 2026 Fall · 开卷考复习重点"
        page.insert_text((margin, fb), left, fontsize=6.8, color=GRAY, **fk)
        ptext = "第 %d 页 / 共 %d 页" % (pno, total)
        page.insert_text(
            (W - margin - text_w(ptext, 6.8), fb), ptext, fontsize=6.8, color=GRAY, **fk
        )

    try:
        doc.subset_fonts()
    except Exception:
        pass
    tmp = pdf_path + ".tmp"
    doc.save(tmp, garbage=4, deflate=True, clean=True)
    doc.close()
    os.replace(tmp, pdf_path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("用法: stamp_book.py <pdf>")
    main(sys.argv[1])
