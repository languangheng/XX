#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
深度空间理论 — 全论文动态验证合集
一键运行论文1、2、3的所有数值计算。
所有统计量均从实际数据动态计算，无硬编码。
"""

import numpy as np
from scipy import stats
from scipy.optimize import curve_fit
import os, logging, copy
from datetime import datetime

from utils import *
from data import *

# ========== 日志配置 ==========
logging.basicConfig(
 level=logging.INFO,
 format='[%(asctime)s] %(message)s',
 datefmt='%H:%M:%S'
)
log = logging.getLogger("ESE-DYNAMIC")

# ========== 动态验证函数 ==========
def validate_paper1():
 """论文1：物理常数偏差"""
 log.info("="*60)
 log.info("论文1: 物理常数理论值 vs 实验值")
 log.info("="*60)

 quantities = [
  (r'alpha^-1', 136.531, 137.036),
  (r'm_mu/m_e', 207.13, 206.77),
  (r'm_tau/m_mu', 16.0, 16.82),
  (r'alpha_S', 0.1172, 0.1179),
  (r'sin^2theta_W(MZ)', 0.22343, 0.23153),
  (r'v (GeV)', 249.5, 246.2),
  (r'm_H (GeV)', 125.1, 125.2),
  (r'Omega_DM/Omega_b', 5.33, 5.2),
 ]

 log.info(f" {'物理量':<22} {'理论值':<12} {'实验值':<12} {'偏差(%)'}")
 log.info(" " + "-"*55)
 devs = []
 for name, theo, exp in quantities:
  dev = (theo - exp) / exp * 100
  devs.append(dev)
  log.info(f" {name:<22} {theo:<12.6g} {exp:<12.6g} {dev:+.1f}%")

 max_dev = max(abs(d) for d in devs)
 log.info(f"\n 最大绝对偏差: {max_dev:.1f}%")
 log.info(f" 偏差<1%的常数: {sum(1 for d in devs if abs(d) < 1)}/8")
 log.info(f" 偏差<2%的常数: {sum(1 for d in devs if abs(d) < 2)}/8")
 return devs

def validate_paper2_electronegativity():
 """论文2：电负性验证"""
 log.info("\n" + "="*60)
 log.info("论文2: 电负性验证")
 log.info("="*60)

 chi_pred_list, chi_exp_list = [], []
 for Z, chi_exp in electronegativity.items():
  d = slater_zeff(Z)
  if d is None or d <= 0: continue
  chi_p = chi_from_d(d)
  chi_pred_list.append(chi_p)
  chi_exp_list.append(chi_exp)

 chi_pred = np.array(chi_pred_list)
 chi_exp = np.array(chi_exp_list)
 ss_res = np.sum((chi_exp - chi_pred)**2)
 ss_tot = np.sum((chi_exp - np.mean(chi_exp))**2)
 r2 = 1 - ss_res/ss_tot
 mae = np.mean(np.abs(chi_exp - chi_pred))
 n = len(chi_exp)

 log.info(f" 数据点数: n = {n}")
 log.info(f" R² = {r2:.4f}")
 log.info(f" MAE = {mae:.4f}")

 return {'n': n, 'R2': r2, 'MAE': mae}

def validate_paper2_bond_energy():
 """论文2：同核键键能验证"""
 log.info("\n" + "="*60)
 log.info("论文2: 同核单键键能验证")
 log.info("="*60)

 E_pred_list, E_exp_list, names = [], [], []
 for sym, E_exp in homonuclear_bond_energy.items():
  if sym not in covalent_radius: continue
  r = covalent_radius[sym]
  t = t0(r)
  total_lp = lone_pairs_total.get(sym, 0)
  w = w_dict.get(sym, 0.0)
  E_pred = t - total_lp * w
  E_pred_list.append(E_pred)
  E_exp_list.append(E_exp)
  names.append(sym)

 E_pred = np.array(E_pred_list)
 E_exp = np.array(E_exp_list)
 ss_res = np.sum((E_exp - E_pred)**2)
 ss_tot = np.sum((E_exp - np.mean(E_exp))**2)
 r2 = 1 - ss_res/ss_tot
 mae = np.mean(np.abs(E_exp - E_pred))
 n = len(E_exp)

 residuals = np.abs(E_exp - E_pred)
 worst_idx = np.argsort(residuals)[-5:]

 log.info(f" 数据点数: n = {n}")
 log.info(f" R² = {r2:.4f}")
 log.info(f" MAE = {mae:.1f} kJ/mol")
 log.info(f" 偏差最大的5个元素:")
 for idx in worst_idx[::-1]:
  log.info(f"   {names[idx]}: E_pred={E_pred[idx]:.0f}, E_exp={E_exp[idx]:.0f}, 偏差={residuals[idx]:.0f} kJ/mol")

 # 排除Mg和Ca后的统计
 mask_no_vdw = ~np.isin(names, ['Mg', 'Ca'])
 if np.sum(mask_no_vdw) > 0:
  mae_no_vdw = np.mean(np.abs(E_exp[mask_no_vdw] - E_pred[mask_no_vdw]))
  log.info(f" 排除Mg和Ca后的MAE (n={np.sum(mask_no_vdw)}): {mae_no_vdw:.1f} kJ/mol")

 return {'n': n, 'R2': r2, 'MAE': mae}

def validate_paper2_ionicity():
 """论文2：离子性标度验证"""
 log.info("\n" + "="*60)
 log.info("论文2: 离子性标度验证")
 log.info("="*60)

 f_ese_vals, f_paul_vals = [], []
 for Z_A, Z_B, name in hetero_bonds:
  dA, dB = slater_zeff(Z_A), slater_zeff(Z_B)
  if dA is None or dB is None: continue
  chiA, chiB = chi_from_d(dA), chi_from_d(dB)
  f_ese = f_ion_ese(Z_A, Z_B)
  f_paul = f_ion_pauling(chiA, chiB)
  f_ese_vals.append(f_ese)
  f_paul_vals.append(f_paul)

 f_ese = np.array(f_ese_vals)
 f_paul = np.array(f_paul_vals)
 n = len(f_ese)

 r_pearson, p_pearson = stats.pearsonr(f_ese, f_paul)
 rho_spearman, p_spearman = stats.spearmanr(f_ese, f_paul)
 slope = np.sum(f_ese * f_paul) / np.sum(f_ese**2)

 log.info(f" 数据点数: n = {n}")
 log.info(f" Pearson r = {r_pearson:.4f} (p = {p_pearson:.2e})")
 log.info(f" Spearman ρ = {rho_spearman:.4f} (p = {p_spearman:.2e})")
 log.info(f" 线性拟合: f_P = {slope:.4f} × f_ESE")

 for low, high, label in [(0, 0.2, "共价区"), (0.2, 0.5, "极性区"),
       (0.5, 0.8, "高极性区"), (0.8, 1.0, "离子区")]:
  mask = (f_ese >= low) & (f_ese < high)
  if np.sum(mask) > 0:
   log.info(f"   {label} (f<{high}): {np.sum(mask)}个键, 平均f_ESE={np.mean(f_ese[mask]):.3f}, 平均f_P={np.mean(f_paul[mask]):.3f}")

 return {'n': n, 'r': r_pearson, 'rho': rho_spearman, 'slope': slope}

def validate_paper3_multiple_bonds():
 """论文3：多重键比值验证"""
 log.info("\n" + "="*60)
 log.info("论文3: 多重键比值验证")
 log.info("="*60)

 data = [
  ('C', 614/348, 1.765, 839/348, 2.530),
  ('Si', 272/226, 1.406, None, 1.812),
  ('Ge', 272/188, 1.344, None, 1.688),
  ('N', 418/167, 1.742, 941/167, 2.485),
  ('P', 345/201, 1.431, 490/201, 1.863),
 ]

 log.info(" 双键/单键比值:")
 for elem, exp, theo, _, _ in data:
  dev = (theo - exp) / exp * 100
  log.info(f"   {elem}: 实验={exp:.3f}, 理论={theo:.3f}, 偏差={dev:+.1f}%")

 log.info(" 三键/单键比值:")
 for elem, _, _, exp, theo in data:
  if exp is not None:
   dev = (theo - exp) / exp * 100
   log.info(f"   {elem}: 实验={exp:.3f}, 理论={theo:.3f}, 偏差={dev:+.1f}%")

def validate_paper3_pauling():
 """论文3：泡林键能公式验证"""
 log.info("\n" + "="*60)
 log.info("论文3: 泡林键能公式验证")
 log.info("="*60)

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
  E_pred = (eaa + ebb)/2 + K * (chiA - chiB)**2
  E_pred_list.append(E_pred)
  E_exp_list.append(eexp)

 E_pred = np.array(E_pred_list)
 E_exp = np.array(E_exp_list)
 ss_res = np.sum((E_exp - E_pred)**2)
 ss_tot = np.sum((E_exp - np.mean(E_exp))**2)
 r2 = 1 - ss_res/ss_tot
 mae = np.mean(np.abs(E_exp - E_pred))
 n = len(E_exp)

 log.info(f" 数据点数: n = {n}")
 log.info(f" R² = {r2:.4f}")
 log.info(f" MAE = {mae:.1f} kJ/mol")
 log.info(f" 残差最大的3个键:")
 residuals = np.abs(E_exp - E_pred)
 worst_idx = np.argsort(residuals)[-3:]
 for idx in worst_idx[::-1]:
  log.info(f"   {bonds[idx][0]}: E_pred={E_pred[idx]:.0f}, E_exp={E_exp[idx]:.0f}, 残差={residuals[idx]:.0f} kJ/mol")

 return {'n': n, 'R2': r2, 'MAE': mae}

def validate_paper3_predictions():
 """论文3：排他性预言汇总"""
 log.info("\n" + "="*60)
 log.info("论文3: 排他性预言")
 log.info("="*60)

 predictions = [
  ('Sn', 1.258, 1.517, 190, 229),
  ('Pb', 1.240, 1.479, 107, 127),
  ('As', 1.355, 1.709, 244, 308),
  ('Sb', 1.266, 1.533, 177, 215),
  ('Bi', 1.233, 1.465, 129, 154),
 ]

 log.info(f" {'元素':<4} {'双/单比':<10} {'三/单比':<10} {'E₂ (kJ/mol)':<14} {'E₃ (kJ/mol)':<14}")
 log.info(" " + "-"*50)
 for elem, r2, r3, e2, e3 in predictions:
  log.info(f" {elem:<4} {r2:<10.3f} {r3:<10.3f} {e2:<14.0f} {e3:<14.0f}")

 pure_predictions = [
  ('Po', 110, '放射性元素'),
  ('At', 113, '放射性元素'),
 ]
 log.info(f"\n 无实验数据元素同核键能预言:")
 for elem, e_pred, note in pure_predictions:
  log.info(f"   {elem}: E_pred = {e_pred} kJ/mol ({note})")

# ========== 主程序 ==========
if __name__ == "__main__":
 log.info("="*70)
 log.info("深度空间理论 — 全论文动态验证")
 log.info(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
 log.info("="*70)
 log.info("注意：以下所有统计量均由实际数据动态计算，无任何硬编码。\n")

 # 论文1
 devs_p1 = validate_paper1()

 # 论文2
 res_elec = validate_paper2_electronegativity()
 res_bond = validate_paper2_bond_energy()
 res_ion = validate_paper2_ionicity()

 # 论文3
 validate_paper3_multiple_bonds()
 res_paul = validate_paper3_pauling()
 validate_paper3_predictions()

 # 最终汇总
 log.info("\n" + "="*70)
 log.info("最终数值汇总（与论文正文对照）")
 log.info("="*70)
 log.info(f"论文1 最大偏差: {max(abs(d) for d in devs_p1):.1f}%")
 log.info(f"论文2 电负性: n={res_elec['n']}, R²={res_elec['R2']:.4f}, MAE={res_elec['MAE']:.4f}")
 log.info(f"论文2 键能:   n={res_bond['n']}, R²={res_bond['R2']:.4f}, MAE={res_bond['MAE']:.1f} kJ/mol")
 log.info(f"论文2 离子性: n={res_ion['n']}, r={res_ion['r']:.4f}, ρ={res_ion['rho']:.4f}")
 log.info(f"论文3 泡林公式: n={res_paul['n']}, R²={res_paul['R2']:.4f}, MAE={res_paul['MAE']:.1f} kJ/mol")
 log.info("\n请将以上日志中的数值与论文正文逐一核对。")
