#!/usr/bin/env python3
"""把 exam-review/ 下的 16 讲拼成一份可一次打印 / 导出 PDF 的合订本 print-all.html。

用法（在任意目录执行均可）：
    python3 assets/build_print_all.py

修改任意一讲的 HTML 后重新运行一次即可；脚本只生成 print-all.html，不改动其它文件。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "print-all.html"

BOOK_TITLE = "计算机科学导论 2026 Fall · 期末复习重点（全 15 讲）"


def read_index_groups():
    """从 index.html 读取分组与各讲卡片：[(组名, [(href, 讲号, 标题, 重点数, 配图数)])]"""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    groups = []
    for sec in re.findall(r'<section class="sec">(.*?)</section>', html, re.S):
        gname = re.search(r"<h2>(.*?)</h2>", sec).group(1)
        items = re.findall(
            r'<a class="cardx" href="([^"]+)">'
            r'<div class="num">第 (\d+) 讲</div>'
            r'<div class="ttl">([^<]+)</div>'
            r'.*?<span>重点 (\d+)</span><span>配图 (\d+)</span>',
            sec,
            re.S,
        )
        groups.append((gname, items))
    return groups


def extract_body(chapter_path, cid):
    """取出 <div class="wrap"> 内正文（不含页脚），给 id 与页内锚点加讲次前缀。

    图片保留 loading="lazy"，由 app.js 在导出 PDF 前统一改为立即加载并等待完成。
    """
    html = chapter_path.read_text(encoding="utf-8")
    m = re.search(r'<div class="wrap">(.*?)<footer>', html, re.S)
    if not m:
        raise SystemExit("找不到正文：" + chapter_path.name)
    body = m.group(1).strip()
    body = re.sub(r'id="([^"]+)"', lambda mo: 'id="%s-%s"' % (cid, mo.group(1)), body)
    body = re.sub(r'href="#([^"]+)"', lambda mo: 'href="#%s-%s"' % (cid, mo.group(1)), body)
    return body


def build():
    groups = read_index_groups()
    cover_toc = []
    chapters = []

    for gname, items in groups:
        cover_toc.append('      <div class="grp">%s</div>' % gname)
        cover_toc.append("      <ol>")
        for href, num, title, focus, figs in items:
            cid = "c" + href[:2]
            cover_toc.append(
                '        <li><a href="#%s"><span class="num">%s</span>%s</a>'
                '<em>重点 %s · 配图 %s</em></li>' % (cid, num, title, focus, figs)
            )
            body = extract_body(ROOT / href, cid)
            chapters.append(
                '<section class="chapter" id="%s">\n'
                '<div class="ch-no">第 %s 讲 · %s</div>\n'
                "%s\n"
                "</section>" % (cid, num, gname, body)
            )
        cover_toc.append("      </ol>")

    html = """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="上海交通大学计算机科学导论 2026 Fall 期末复习重点合订本：全 15 讲，一键打印或导出 PDF。">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" onload="renderMathInElement(document.body,{delimiters:[{left:'\\\\(',right:'\\\\)',display:false}],throwOnError:false,ignoredTags:['script','noscript','style','textarea','pre','code']});"></script>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/book.css">
</head><body class="book" data-autoprint>
<div class="topbar book-bar">
  <a class="brand" href="index.html"><span class="cn-mark">CS</span>计算机科学导论 · 期末复习重点</a>
  <span class="sep">/</span>
  <span class="title">全 15 讲合订本</span>
  <div class="topbar-actions">
    <button class="print-btn" type="button" data-print title="打开打印窗口，选择「另存为 PDF」或直接打印">导出 PDF</button>
  </div>
</div>
<main class="book-wrap">
  <section class="book-cover">
    <div class="kicker">SJTU · CS0502 · 2026 FALL</div>
    <h1>期末复习重点 · 合订本</h1>
    <p class="book-sub">全 15 讲 · 开卷考打印版</p>
    <p class="book-tip">点击右上角「导出 PDF」，在打印窗口中选择「另存为 PDF」或直接打印；各讲连续排版，不另起新页。</p>
    <nav class="book-toc">
      <h2>目录</h2>
%(toc)s
    </nav>
  </section>
%(chapters)s
  <footer>上海交通大学 · 计算机科学导论 2026 Fall · 开卷考复习重点</footer>
</main>
<script src="assets/app.js"></script>
</body></html>
""" % {
        "title": BOOK_TITLE,
        "toc": "\n".join(cover_toc),
        "chapters": "\n".join(chapters),
    }

    OUT.write_text(html, encoding="utf-8")
    print("已生成 %s（%d 讲，%d KB）" % (OUT.name, len(chapters), len(html.encode("utf-8")) // 1024))


if __name__ == "__main__":
    build()