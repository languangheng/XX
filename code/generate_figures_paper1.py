#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
论文1 插图生成脚本
生成：物理常数偏差图，三代轻子质量谱
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import os, logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s', datefmt='%H:%M:%S')
log = logging.getLogger("Paper1-Figures")

OUTPUT_DIR = "figures_paper1"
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

# ========== 图1：物理常数偏差 ==========
log.info("="*60)
log.info("图1: 标准模型常数 — 理论值 vs 实验值")
log.info("="*60)

quantities = [
 (r'$\alpha^{-1}$', 136.531, 137.036),
 (r'$m_\mu/m_e$', 207.13, 206.77),
 (r'$m_\tau/m_\mu$', 16.0, 16.82),
 (r'$\alpha_S$', 0.1172, 0.1179),
 (r'$\sin^2\theta_W^{\mathrm{eff}}$', 0.22343, 0.23153),
 (r'$v$ (GeV)', 249.5, 246.2),
 (r'$m_H$ (GeV)', 125.1, 125.2),
 (r'$\Omega_{DM}/\Omega_b$', 5.33, 5.2),
]

labels = [q[0] for q in quantities]
devs = [(q[1] - q[2]) / q[2] * 100 for q in quantities]

fig, ax = plt.subplots(figsize=(8, 5))
colors = ['steelblue' if abs(d) < 2 else 'indianred' for d in devs]
bars = ax.barh(labels, devs, color=colors, edgecolor='white')
ax.axvline(0, color='black', linewidth=0.8)
ax.set_xlabel('Deviation from experiment (%)')
ax.set_title('Standard Model Constants: Theory vs Experiment')
for bar, d in zip(bars, devs):
 x = d + (0.3 if d >= 0 else -0.3)
 ax.text(x, bar.get_y() + bar.get_height()/2, f'{d:+.1f}%', va='center', fontsize=10)
ax.grid(True, linestyle=':', alpha=0.4, axis='x')
ax.xaxis.set_minor_locator(AutoMinorLocator())
plt.tight_layout()
save_fig(fig, 'fig2_constant_deviation')
plt.close()

# ========== 图2：轻子质量谱 ==========
log.info("图2: 三代轻子质量谱")
leptons = ['Electron (e)', 'Muon (μ)', 'Tau (τ)']
exp_mass = [0.511, 105.66, 1776.86]
theo_mass = [0.511, 0.511 * 207.13, 0.511 * 207.13 * 16.0]

x = np.arange(len(leptons))
width = 0.35

fig, ax = plt.subplots(figsize=(7, 5))
bars1 = ax.bar(x - width/2, theo_mass, width, label='Theory (this work)', color='steelblue', edgecolor='white')
bars2 = ax.bar(x + width/2, exp_mass, width, label='Experiment (PDG)', color='indianred', edgecolor='white')
ax.set_ylabel('Mass (MeV)')
ax.set_title('Charged Lepton Mass Spectrum')
ax.set_xticks(x)
ax.set_xticklabels(leptons)
ax.set_yscale('log')
ax.legend()
ax.grid(True, linestyle=':', alpha=0.4, axis='y')
for bar, mass in zip(bars1, theo_mass):
 ax.text(bar.get_x() + bar.get_width()/2, mass * 1.2, f'{mass:.1f}', ha='center', va='bottom', fontsize=8)
for bar, mass in zip(bars2, exp_mass):
 ax.text(bar.get_x() + bar.get_width()/2, mass * 1.2, f'{mass:.1f}', ha='center', va='bottom', fontsize=8)
plt.tight_layout()
save_fig(fig, 'fig3_lepton_mass_spectrum')
plt.close()

log.info("\n所有插图已保存至 " + OUTPUT_DIR)
