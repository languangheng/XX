# -*- coding: utf-8 -*-
import os, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE, 'README.md'), 'r', encoding='utf-8') as f:
    readme = f.read()

chapter_order = [
    ('01_empty_set.md',           '第一章：空集的自指涉——理论的起点'),
    ('02_signature_network.md',   '第二章：签名网络与临界态'),
    ('03_sigma4_kc34.md',         '第三章：σ=4 和 k_c=3/4 的严格推导'),
    ('04_effective_depth.md',     '第四章：深度空间与元素的有效深度'),
    ('05_slater_derivation.md',   '第五章：斯莱特规则的第一原理推导'),
    ('06_electronegativity.md',   '第六章：电负性的深度空间起源'),
    ('07_bond_tunneling.md',      '第七章：化学键的隧穿机制'),
    ('08_ionicity.md',            '第八章：离子性标度'),
    ('09_multiple_bonds.md',      '第九章：多重键与σ/π通道'),
    ('10_vsepr.md',               '第十章：VSEPR分子几何'),
    ('11_physics_constants.md',   '第十一章：物理常数的推导'),
    ('12_predictions.md',         '第十二章：排他性预言与实验检验'),
    ('13_boundaries.md',          '第十三章：理论边界与开放问题'),
    ('epilogue.md',               '后记：理论的回声'),
]

chapters = []
for fname, title in chapter_order:
    with open(os.path.join(BASE, 'chapters', fname), 'r', encoding='utf-8') as f:
        content = f.read()
    chapters.append((title, content))

with open(os.path.join(BASE, 'appendix', 'code_reproduction.md'), 'r', encoding='utf-8') as f:
    appendix = f.read()

# Build combined markdown
parts = []
parts.append('# 深度空间理论（ESE Theory）\n\n')
parts.append(readme)
parts.append('\n\n')

for title, content in chapters:
    parts.append(f'# {title}\n\n')
    parts.append(content)
    parts.append('\n\n')

parts.append('# 附录：Python代码库与复现指南\n\n')
parts.append(appendix)

combined_md = ''.join(parts)

md_path = os.path.join(BASE, 'combined.md')
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(combined_md)

print(f'combined.md: {os.path.getsize(md_path)} bytes')

# Convert to docx with pandoc
# --from markdown+tex_math_dollars: $...$ = inline math, $$...$$ = display math
# pandoc auto-converts TeX math to OMML in docx output
pandoc = os.path.join(os.environ['LOCALAPPDATA'], 'Pandoc', 'pandoc-3.10', 'pandoc.exe')
docx_path = os.path.join(BASE, 'ESE_Theory.docx')

cmd = [
    pandoc,
    md_path,
    '-o', docx_path,
    '--from', 'markdown+tex_math_dollars',
    '--to', 'docx',
    '--standalone',
    '--toc',
    '--toc-depth=2',
    '--metadata', 'title=ESE Theory',
]

print('Running pandoc...')
result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
if result.returncode == 0:
    print(f'docx: {os.path.getsize(docx_path)} bytes')
    print('SUCCESS')
else:
    print(f'STDERR: {result.stderr}')
    if result.stdout:
        print(f'STDOUT: {result.stdout}')
    print(f'Return code: {result.returncode}')
