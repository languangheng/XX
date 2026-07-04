#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Build HTML site from markdown files with MathJax support.
Output goes to docs/ folder for Gitee Pages.
"""

import markdown
import os, re, shutil

ROOT = r"C:\Users\languangheng\.qclaw\workspace-tfxjjhfnjialcuju\addiplicative_paradigm\git"
DOCS = os.path.join(ROOT, "docs")
os.makedirs(DOCS, exist_ok=True)

# Chapter order for nav
CHAPTERS = [
    ("01_empty_set", "第一章：空集的自指涉"),
    ("02_signature_network", "第二章：签名网络与临界态"),
    ("03_sigma4_kc34", "第三章：σ=4 和 k_c=3/4"),
    ("04_effective_depth", "第四章：深度空间与有效深度"),
    ("05_slater_derivation", "第五章：斯莱特规则推导"),
    ("06_electronegativity", "第六章：电负性的深度空间起源"),
    ("07_bond_tunneling", "第七章：化学键的隧穿机制"),
    ("08_ionicity", "第八章：离子性标度"),
    ("09_multiple_bonds", "第九章：多重键与σ/π通道"),
    ("10_vsepr", "第十章：VSEPR分子几何"),
    ("11_physics_constants", "第十一章：物理常数的推导"),
    ("12_predictions", "第十二章：排他性预言"),
    ("13_boundaries", "第十三章：理论边界与开放问题"),
]

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — 深度空间理论</title>
<style>
  body {{
    max-width: 860px; margin: 0 auto; padding: 20px 24px 60px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", "Microsoft YaHei", sans-serif;
    font-size: 16px; line-height: 1.75; color: #222;
    background: #fdfdfd;
  }}
  h1 {{ font-size: 1.8em; border-bottom: 2px solid #1a5276; padding-bottom: 8px; margin-top: 0.5em; }}
  h2 {{ font-size: 1.4em; margin-top: 1.8em; border-bottom: 1px solid #ddd; padding-bottom: 4px; }}
  h3 {{ font-size: 1.15em; margin-top: 1.5em; }}
  table {{ border-collapse: collapse; width: 100%; margin: 1em 0; }}
  th, td {{ border: 1px solid #ccc; padding: 8px 12px; text-align: left; }}
  th {{ background: #eaf2f8; }}
  code {{ background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-size: 0.92em; }}
  pre {{ background: #282c34; color: #abb2bf; padding: 16px 20px; border-radius: 6px; overflow-x: auto; font-size: 0.9em; line-height: 1.5; }}
  pre code {{ background: none; padding: 0; color: inherit; }}
  blockquote {{ border-left: 4px solid #1a5276; margin: 1em 0; padding: 8px 20px; background: #f0f5fa; color: #333; }}
  a {{ color: #1a5276; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .nav {{ display: flex; justify-content: space-between; margin: 2em 0 1em; flex-wrap: wrap; gap: 8px; }}
  .nav a {{ padding: 6px 14px; background: #1a5276; color: #fff; border-radius: 4px; font-size: 0.92em; }}
  .nav a:hover {{ background: #2471a3; text-decoration: none; }}
  .toc {{ background: #f8f9fa; border: 1px solid #e0e0e0; border-radius: 8px; padding: 16px 24px; margin: 1em 0; }}
  .toc h3 {{ margin-top: 0; }}
  .toc ul {{ padding-left: 1.2em; }}
  .footer {{ margin-top: 3em; padding-top: 1em; border-top: 1px solid #ddd; font-size: 0.85em; color: #888; text-align: center; }}
  img {{ max-width: 100%; height: auto; }}
  @media (max-width: 600px) {{ body {{ padding: 12px 14px 40px; font-size: 15px; }} }}
</style>
<script>
MathJax = {{
  tex: {{
    inlineMath: [['$','$'], ['\\\\(','\\\\)']],
    displayMath: [['$$','$$'], ['\\\\[','\\\\]']],
    processEscapes: true
  }},
  options: {{ ignoreHtmlClass: 'no-mathjax' }}
}};
</script>
<script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
</head>
<body>
{nav}
{content}
<div class="footer">
  <p>深度空间理论（ESE Theory）&copy; 蓝光恒 &mdash; DOI: 10.5281/zenodo.21195359</p>
  <p>版权保护：<a href="https://ipr.tsa.cn/">IPR.TSA.CN</a></p>
</div>
</body>
</html>'''


def build_nav(current_idx=None):
    """Generate navigation bar HTML"""
    parts = ['<div class="nav">']
    parts.append('<a href="index.html">← 主页</a>')
    if current_idx is not None:
        if current_idx > 0:
            prev_file = CHAPTERS[current_idx - 1][0]
            parts.append(f'<a href="{prev_file}.html">← 上一章</a>')
        if current_idx < len(CHAPTERS) - 1:
            next_file = CHAPTERS[current_idx + 1][0]
            parts.append(f'<a href="{next_file}.html">下一章 →</a>')
    parts.append('<a href="appendix.html">附录 →</a>')
    parts.append('</div>')
    return ''.join(parts)


def convert_md_to_html(md_path):
    """Read markdown file and convert to HTML body"""
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    # Fix common LaTeX issues: \x_b → replace backslash-underscore patterns safely
    # MathJax handles $...$ and $$...$$ natively

    # Remove first <h1> since template provides title
    md_text = re.sub(r'^# .+\n+', '', md_text, count=1)

    html_body = markdown.markdown(md_text, extensions=['fenced_code', 'tables', 'codehilite'])
    return html_body


def build_chapter_page(filename, title, idx):
    """Build a single chapter HTML page"""
    md_path = os.path.join(ROOT, "chapters", f"{filename}.md")
    if not os.path.exists(md_path):
        print(f"  SKIP: {filename}.md not found")
        return

    body = convert_md_to_html(md_path)
    nav = build_nav(idx)
    html = HTML_TEMPLATE.format(title=title, content=body, nav=nav)

    out_path = os.path.join(DOCS, f"{filename}.html")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  OK: {filename}.html")


def build_appendix():
    """Build appendix page"""
    md_path = os.path.join(ROOT, "appendix", "code_reproduction.md")
    body = convert_md_to_html(md_path)
    nav = '<div class="nav"><a href="index.html">← 主页</a><a href="13_boundaries.html">← 上一章</a></div>'
    html = HTML_TEMPLATE.format(title="附录：Python 代码库与复现指南", content=body, nav=nav)
    out_path = os.path.join(DOCS, "appendix.html")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  OK: appendix.html")


def build_index():
    """Build homepage from README.md"""
    md_path = os.path.join(ROOT, "README.md")
    body = convert_md_to_html(md_path)

    # Add chapter TOC after the nav
    toc_html = '<div class="toc"><h3>📖 章节目录</h3><ul>'
    for filename, title in CHAPTERS:
        toc_html += f'<li><a href="{filename}.html">{title}</a></li>'
    toc_html += '<li><a href="appendix.html">附录：Python 代码库与复现指南</a></li>'
    toc_html += '</ul></div>'

    nav = '<div class="nav"><a href="01_empty_set.html">开始阅读 →</a></div>'
    html = HTML_TEMPLATE.format(
        title="深度空间理论（ESE Theory）",
        content=nav + toc_html + body,
        nav=''
    )
    out_path = os.path.join(DOCS, "index.html")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  OK: index.html")


def main():
    print("Building HTML site with MathJax...")
    print("=" * 50)

    build_index()
    for idx, (filename, title) in enumerate(CHAPTERS):
        build_chapter_page(filename, title, idx)
    build_appendix()

    # Count output
    files = os.listdir(DOCS)
    print(f"\nDone! {len(files)} HTML files in docs/")
    print("Enable Gitee Pages: https://gitee.com/languangheng/XX/pages")
    print(f"Site URL: https://languangheng.gitee.io/XX")


if __name__ == "__main__":
    main()
