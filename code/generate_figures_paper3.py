#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
论文3 插图生成脚本
生成：多重键比值对比图，泡林键能公式验证图
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import os, logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s', datefmt='%H:%M:%S')
log = logging.getLogger("Paper3-Figures")

OUTPUT_DIR = "figures_paper3"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams.update({
 'font.family': 'serif', 'font.size': 12,
 'axes.labelsize': 14, 'axes.titlesize': 16,
 'legend.fontsize': 11, 'figure.dpi': 150,
 'savefig.dpi': 300, 'savefig.bbox': 'tight',
})

def save_fig(fig, name):
 for ext in ['pdf', 'png']:
  path = os.path.join(OUTPUT_DIR, f"{name}.{ext}")
  fig.savefig(path)
  log.info(f"   {ext.upper()}: {path}")

# ========== 图1：多重键比值 ==========
log.info("="*60)
log.info("图1: 多重键比值 — 理论值 vs 实验值")
log.info("="*60)

data = [
 ('C', 614/348, 1.765, 839/348, 2.530),
 ('Si', 272/226, 1.406, None, 1.812),
 ('Ge', 272/188, 1.344, None, 1.688),
 ('N', 418/167, 1.742, 941/167, 2.485),
 ('P', 345/201, 1.431, 490/201, 1.863),
]

labels = [d[0] for d in data]
ratio2_exp = [d[1] for d in data]
ratio2_theo = [d[2] for d in data]
ratio3_exp = [d[3] for d in data if d[3] is not None]
ratio3_theo = [d[4] for d in data if d[3] is not None]
labels3 = [d[0] for d in data if d[3] is not None]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
width = 0.35

# 双键
x = np.arange(len(labels))
bars1 = ax1.bar(x - width/2, ratio2_exp, width, label='Experiment', color='indianred', edgecolor='white')
bars2 = ax1.bar(x + width/2, ratio2_theo, width, label='Theory (this work)', color='steelblue', edgecolor='white')
ax1.set_ylabel('Double/Single bond ratio')
ax1.set_title('Double Bond Ratios')
ax1.set_xticks(x); ax1.set_xticklabels(labels)
ax1.legend(); ax1.grid(True, linestyle=':', alpha=0.4, axis='y')
for bar, val in zip(bars1, ratio2_exp):
 ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f'{val:.3f}', ha='center', fontsize=8)
for bar, val in zip(bars2, ratio2_theo):
 ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f'{val:.3f}', ha='center', fontsize=8)

# 三键
x3 = np.arange(len(labels3))
bars3 = ax2.bar(x3 - width/2, ratio3_exp, width, label='Experiment', color='indianred', edgecolor='white')
bars4 = ax2.bar(x3 + width/2, ratio3_theo, width, label='Theory (this work)', color='steelblue', edgecolor='white')
ax2.set_ylabel('Triple/Single bond ratio')
ax2.set_title('Triple Bond Ratios')
ax2.set_xticks(x3); ax2.set_xticklabels(labels3)
ax2.legend(); ax2.grid(True, linestyle=':', alpha=0.4, axis='y')
for bar, val in zip(bars3, ratio3_exp):
 ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03, f'{val:.3f}', ha='center', fontsize=8)
for bar, val in zip(bars4, ratio3_theo):
 ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03, f'{val:.3f}', ha='center', fontsize=8)

plt.tight_layout()
save_fig(fig, 'fig4_multiple_bond_ratios')
plt.close()

# ========== 图2：泡林键能公式 ==========
log.info("图2: 泡林键能公式验证")
K = 84.1
bonds = [
 ('H-F', 436, 155, 2.20, 3.98, 569),
 ('H-Cl', 436, 242, 2.20, 3.16, 431.4),
 ('H-Br', 436, 193, 2.20, 2.96, 366.2),
 ('H-I', 436, 151, 2.20, 2.66, 298.7),
 ('C-F', 348, 155, 2.55, 3.98, 552),
 ('C-Cl', 348, 242, 2.55, 3.16, 397),
 ('C-Br', 348, 193, 2.55, 2.96, 280),
 ('C-I', 348, 151, 2.55, 2.66, 209),
 ('Si-F', 226, 155, 1.90, 3.98, 565),
 ('Si-Cl', 226, 242, 1.90, 3.16, 381),
 ('Si-Br', 226, 193, 1.90, 2.96, 310),
 ('Si-I', 226, 151, 1.90, 2.66, 234),
 ('Ge-Cl', 188, 242, 2.01, 3.16, 350),
 ('Sn-Cl', 151, 242, 1.96, 3.16, 318),
 ('Sn-Br', 151, 193, 1.96, 2.96, 272),
]

E_pred_list, E_exp_list = [], []
for name, eaa, ebb, chiA, chiB, eexp in bonds:
 E_pred_list.append((eaa + ebb)/2 + K * (chiA - chiB)**2)
 E_exp_list.append(eexp)

E_pred = np.array(E_pred_list); E_exp = np.array(E_exp_list)
ss_res = np.sum((E_exp - E_pred)**2); ss_tot = np.sum((E_exp - np.mean(E_exp))**2)
r2 = 1 - ss_res/ss_tot; mae = np.mean(np.abs(E_exp - E_pred)); n = len(E_exp)

fig, ax = plt.subplots(figsize=(7, 6))
ax.scatter(E_pred, E_exp, c='seagreen', edgecolors='white', s=60, zorder=5)
max_e = max(E_pred.max(), E_exp.max()) + 20
ax.plot([0, max_e], [0, max_e], 'k--', alpha=0.5, label='Ideal')
ax.set_xlim(0, max_e); ax.set_ylim(0, max_e)
ax.set_xlabel('Predicted bond energy (kJ/mol)')
ax.set_ylabel('Experimental bond energy (kJ/mol)')
ax.set_title('Pauling Bond Energy Formula Validation')
ax.text(max_e*0.05, max_e*0.85, f'$R^2 = {r2:.4f}$\nMAE = {mae:.1f} kJ/mol\nn = {n}',
  fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
ax.legend(loc='lower right'); ax.grid(True, linestyle=':', alpha=0.4)
plt.tight_layout()
save_fig(fig, 'fig5_pauling_bond_energy')
plt.close()

log.info("\n所有插图已保存至 " + OUTPUT_DIR)
