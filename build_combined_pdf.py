# -*- coding: utf-8 -*-
"""
Merge all chapters + README + appendix into a single HTML file,
then use the browser to print to PDF via weasyprint, or fall back to markdown->HTML.
"""
import os
import re
import base64

BASE = os.path.dirname(os.path.abspath(__file__))

# Step 1: Read all content
with open(os.path.join(BASE, 'README.md'), 'r', encoding='utf-8') as f:
    readme = f.read()

chapter_order = [
    ('01_empty_set.md', '\u7b2c\u4e00\u7ae0\uff1a\u7a7a\u96c6\u7684\u81ea\u6307\u6d89\u2014\u2014\u7406\u8bba\u7684\u8d77\u70b9'),
    ('02_signature_network.md', '\u7b2c\u4e8c\u7ae0\uff1a\u7b7e\u540d\u7f51\u7edc\u4e0e\u4e34\u754c\u6001'),
    ('03_sigma4_kc34.md', '\u7b2c\u4e09\u7ae0\uff1a\u03c3=4 \u548c k_c=3/4 \u7684\u4e25\u683c\u63a8\u5bfc'),
    ('04_effective_depth.md', '\u7b2c\u56db\u7ae0\uff1a\u6df1\u5ea6\u7a7a\u95f4\u4e0e\u5143\u7d20\u7684\u6709\u6548\u6df1\u5ea6'),
    ('05_slater_derivation.md', '\u7b2c\u4e94\u7ae0\uff1a\u65af\u83b1\u7279\u89c4\u5219\u7684\u7b2c\u4e00\u539f\u7406\u63a8\u5bfc'),
    ('06_electronegativity.md', '\u7b2c\u516d\u7ae0\uff1a\u7535\u8d1f\u6027\u7684\u6df1\u5ea6\u7a7a\u95f4\u8d77\u6e90'),
    ('07_bond_tunneling.md', '\u7b2c\u4e03\u7ae0\uff1a\u5316\u5b66\u952e\u7684\u96a7\u7a7f\u673a\u5236'),
    ('08_ionicity.md', '\u7b2c\u516b\u7ae0\uff1a\u79bb\u5b50\u6027\u6807\u5ea6'),
    ('09_multiple_bonds.md', '\u7b2c\u4e5d\u7ae0\uff1a\u591a\u91cd\u952e\u4e0e\u03c3/\u03c0\u901a\u9053'),
    ('10_vsepr.md', '\u7b2c\u5341\u7ae0\uff1aVSEPR\u5206\u5b50\u51e0\u4f55'),
    ('11_physics_constants.md', '\u7b2c\u5341\u4e00\u7ae0\uff1a\u7269\u7406\u5e38\u6570\u7684\u63a8\u5bfc'),
    ('12_predictions.md', '\u7b2c\u5341\u4e8c\u7ae0\uff1a\u6392\u4ed6\u6027\u9884\u8a00\u4e0e\u5b9e\u9a8c\u68c0\u9a8c'),
    ('13_boundaries.md', '\u7b2c\u5341\u4e09\u7ae0\uff1a\u7406\u8bba\u8fb9\u754c\u4e0e\u5f00\u653e\u95ee\u9898'),
    ('epilogue.md', '\u540e\u8bb0\uff1a\u7406\u8bba\u7684\u56de\u58f0'),
]

chapters = []
for fname, title in chapter_order:
    with open(os.path.join(BASE, 'chapters', fname), 'r', encoding='utf-8') as f:
        content = f.read()
    chapters.append((title, content))

with open(os.path.join(BASE, 'appendix', 'code_reproduction.md'), 'r', encoding='utf-8') as f:
    appendix = f.read()

# Step 2: Combine into one big markdown
parts = []
parts.append('# \u6df1\u5ea6\u7a7a\u95f4\u7406\u8bba\uff08ESE Theory\uff09\n\n')
parts.append(readme)
parts.append('\n\n---\n\n')

for title, content in chapters:
    parts.append(f'# {title}\n\n')
    parts.append(content)
    parts.append('\n\n---\n\n')

parts.append('# \u9644\u5f55\uff1aPython\u4ee3\u7801\u5e93\u4e0e\u590d\u73b0\u6307\u5357\n\n')
parts.append(appendix)

combined_md = ''.join(parts)

# Step 3: Convert to HTML with MathJax + print-ready CSS
import markdown

# Pre-process: convert $$...$$ and $...$ to HTML for markdown safety
# Actually markdown will pass through raw HTML, so we can wrap them
md_html = markdown.markdown(combined_md, extensions=['tables', 'fenced_code', 'codehilite', 'toc', 'nl2br'])

html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>深度空间理论（ESE Theory）</title>
<script>
MathJax = {{
  tex: {{
    inlineMath: [['$','$'], ['\\\\(','\\\\)']],
    displayMath: [['$$','$$'], ['\\\\[','\\\\]']],
    processEscapes: true
  }},
  svg: {{ fontCache: 'global' }}
}};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js" async></script>
<style>
@page {{
  size: A4;
  margin: 2cm 2.5cm;
  @bottom-center {{
    content: counter(page);
    font-family: "SimSun", serif;
    font-size: 9pt;
  }}
}}
body {{
  font-family: "SimSun", "Microsoft YaHei", serif;
  font-size: 11pt;
  line-height: 1.8;
  color: #333;
  max-width: 100%;
}}
h1 {{
  font-family: "SimHei", "Microsoft YaHei", sans-serif;
  font-size: 18pt;
  text-align: center;
  page-break-before: always;
  margin-top: 2em;
  border-bottom: 2px solid #2c3e50;
  padding-bottom: 6pt;
}}
h1:first-of-type {{ page-break-before: avoid; }}
h2 {{
  font-family: "SimHei", "Microsoft YaHei", sans-serif;
  font-size: 14pt;
  margin-top: 1.2em;
  border-bottom: 1px solid #bdc3c7;
  padding-bottom: 3pt;
}}
h3 {{
  font-family: "SimHei", "Microsoft YaHei", sans-serif;
  font-size: 12pt;
  margin-top: 1em;
}}
table {{
  border-collapse: collapse;
  width: 100%;
  margin: 1em 0;
  font-size: 9pt;
}}
th, td {{
  border: 1px solid #aaa;
  padding: 4px 8px;
  text-align: left;
}}
th {{ background-color: #2c3e50; color: white; }}
code {{
  background: #f5f5f5;
  padding: 1px 4px;
  font-family: "Consolas", "Courier New", monospace;
  font-size: 9pt;
  border-radius: 2px;
}}
pre {{
  background: #f5f5f5;
  border: 1px solid #ddd;
  padding: 8px 12px;
  overflow-x: auto;
  font-size: 9pt;
  line-height: 1.4;
  border-radius: 4px;
}}
blockquote {{
  border-left: 3px solid #3498db;
  margin: 1em 0;
  padding: 0.5em 1em;
  background: #f0f7fb;
  color: #2c3e50;
}}
a {{ color: #2980b9; text-decoration: none; }}
hr {{ border: none; border-top: 1px solid #ddd; margin: 2em 0; }}
em {{ font-style: italic; }}
strong {{ font-weight: bold; }}
@media print {{
  body {{ font-size: 10pt; }}
  h1 {{ font-size: 16pt; }}
  h2 {{ font-size: 13pt; }}
}}
</style>
</head>
<body>
{content}
</body>
</html>
'''

html_content = html_template.format(content=md_html)

html_path = os.path.join(BASE, 'combined.html')
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f'HTML written: {html_path}')
print(f'Size: {os.path.getsize(html_path)} bytes')

# Step 4: Try weasyprint
try:
    from weasyprint import HTML
    pdf_path = os.path.join(BASE, 'ESE_Theory.pdf')
    HTML(filename=html_path).write_pdf(pdf_path)
    print(f'PDF generated via weasyprint: {pdf_path}')
    print(f'Size: {os.path.getsize(pdf_path)} bytes')
except ImportError:
    print('weasyprint not installed, HTML-only mode')
    print('Please open combined.html in browser and print to PDF (Ctrl+P)')
except Exception as e:
    print(f'WeasyPrint error: {e}')
    print('HTML ready at: ' + html_path)

print('\nDone.')
