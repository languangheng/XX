#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
论文2 插图生成脚本
生成：电负性验证，同核键能验证，离子性标度验证
"""

import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import os, logging

from utils import *
from data import *

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s', datefmt='%H:%M:%S')
log = logging.getLogger("Paper2-Figures")

OUTPUT_DIR = "figures"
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
  log.info(f" ✓ {path}")

# ========== 图1：电负性 ==========
log.info("图1: 电负性验证")
chi_pred_list, chi_exp_list = [], []
for Z, chi_exp in electronegativity.items():
 d = slater_zeff(Z)
 if d is None or d <= 0: continue
 chi_pred_list.append(chi_from_d(d))
 chi_exp_list.append(chi_exp)

chi_pred = np.array(chi_pred_list)
chi_exp = np.array(chi_exp_list)
ss_res = np.sum((chi_exp - chi_pred)**2)
ss_tot = np.sum((chi_exp - np.mean(chi_exp))**2)
r2 = 1 - ss_res/ss_tot
mae = np.mean(np.abs(chi_exp - chi_pred))
n = len(chi_exp)

fig, ax = plt.subplots(figsize=(7, 5.5))
ax.scatter(chi_pred, chi_exp, c='steelblue', edgecolors='white', s=60, zorder=5)
lims = [0.5, 4.2]
ax.plot(lims, lims, 'k--', alpha=0.5, label='Ideal')
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_xlabel('Predicted χ')
ax.set_ylabel('Experimental χ (Pauling)')
ax.set_title('Electronegativity Validation')
ax.text(0.7, 3.9, f'$R^2 = {r2:.4f}$\nMAE = {mae:.3f}\nn = {n}',
  fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
ax.legend(loc='lower right'); ax.grid(True, linestyle=':', alpha=0.4)
save_fig(fig, 'fig1_electronegativity')
plt.close()

# ========== 图2：同核键能 ==========
log.info("图2: 同核键能验证")
E_pred_list, E_exp_list, names = [], [], []
for sym, E_exp in homonuclear_bond_energy.items():
 if sym not in covalent_radius: continue
 r = covalent_radius[sym]
 t = t0(r)
 total_lp = lone_pairs_total.get(sym, 0)
 w = w_dict.get(sym, 0.0)
 E_pred = t - total_lp * w
 E_pred_list.append(E_pred); E_exp_list.append(E_exp); names.append(sym)

E_pred = np.array(E_pred_list); E_exp = np.array(E_exp_list)
ss_res = np.sum((E_exp - E_pred)**2); ss_tot = np.sum((E_exp - np.mean(E_exp))**2)
r2 = 1 - ss_res/ss_tot; mae = np.mean(np.abs(E_exp - E_pred)); n = len(E_exp)

fig, ax = plt.subplots(figsize=(7, 5.5))
ax.scatter(E_pred, E_exp, c='indianred', edgecolors='white', s=60, zorder=5)
max_e = max(E_pred.max(), E_exp.max()) + 20
ax.plot([0, max_e], [0, max_e], 'k--', alpha=0.5, label='Ideal')
ax.set_xlim(0, max_e); ax.set_ylim(0, max_e)
ax.set_xlabel('Predicted E (kJ/mol)'); ax.set_ylabel('Experimental E (kJ/mol)')
ax.set_title('Homonuclear Single Bond Energy Validation')
ax.text(max_e*0.05, max_e*0.85, f'$R^2 = {r2:.4f}$\nMAE = {mae:.1f} kJ/mol\nn = {n}',
  fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
ax.legend(loc='lower right'); ax.grid(True, linestyle=':', alpha=0.4)
save_fig(fig, 'fig2_bond_energy')
plt.close()

# ========== 图3：离子性标度 ==========
log.info("图3: 离子性标度验证")
f_ese_vals, f_paul_vals = [], []
for Z_A, Z_B, name in hetero_bonds:
 dA, dB = slater_zeff(Z_A), slater_zeff(Z_B)
 if dA is None or dB is None: continue
 chiA, chiB = chi_from_d(dA), chi_from_d(dB)
 f_ese_vals.append(f_ion_ese(Z_A, Z_B))
 f_paul_vals.append(f_ion_pauling(chiA, chiB))

f_ese = np.array(f_ese_vals); f_paul = np.array(f_paul_vals)
r, _ = stats.pearsonr(f_ese, f_paul)
slope = np.sum(f_ese * f_paul) / np.sum(f_ese**2)
n = len(f_ese)

fig, ax = plt.subplots(figsize=(7, 5.5))
ax.scatter(f_ese, f_paul, c='seagreen', edgecolors='white', s=60, zorder=5)
x_line = np.linspace(0, 1, 100)
ax.plot(x_line, slope*x_line, '--', color='gray', alpha=0.7, label=f'$f_P = {slope:.3f} f_{{ESE}}$')
ax.plot([0,1],[0,1], 'k:', alpha=0.3)
ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02)
ax.set_xlabel('Deep‑space ionicity $f_{ion}$')
ax.set_ylabel('Pauling ionicity $f_P$')
ax.set_title('Ionicity Scale Comparison')
ax.text(0.05, 0.92, f'$r = {r:.4f}$\nn = {n}',
  fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
ax.legend(loc='lower right'); ax.grid(True, linestyle=':', alpha=0.4)
save_fig(fig, 'fig3_ionicity')
plt.close()

log.info("\n所有插图已保存至 " + OUTPUT_DIR)
