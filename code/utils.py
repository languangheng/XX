import numpy as np

# 电子填充顺序 (Aufbau principle)
filling_order = [
 ('1s',2), ('2s',2), ('2p',6), ('3s',2), ('3p',6),
 ('4s',2), ('3d',10), ('4p',6), ('5s',2), ('4d',10),
 ('5p',6), ('6s',2), ('4f',14), ('5d',10), ('6p',6),
 ('7s',2), ('5f',14), ('6d',10), ('7p',6)
]

def get_config(Z):
 """返回电子组态 {(n,l): count}"""
 config = {}
 rem = Z
 for orb, cap in filling_order:
  n = int(orb[0])
  l = {'s':0, 'p':1, 'd':2, 'f':3}[orb[1]]
  fill = min(cap, rem)
  if fill > 0:
   config[(n,l)] = fill
  rem -= fill
  if rem == 0:
   break
 return config

def slater_zeff(Z):
 """
 计算元素的有效深度 d_eff (价电子)
 返回: d_eff, 如果无法计算则返回 None
 """
 config = get_config(Z)
 if not config:
  return None
 max_n = max(n for (n,l) in config)
 # 价电子优先 s, 再 p, 再 d
 if (max_n,0) in config:
  vn, vl = max_n, 0
 elif (max_n,1) in config:
  vn, vl = max_n, 1
 else:
  if (max_n,2) in config:
   vn, vl = max_n, 2
  elif (max_n-1,2) in config:
   vn, vl = max_n-1, 2
  else:
   return None

 def group(n,l):
  if l <= 1: return (n,'sp')
  elif l == 2: return (n,'d')
  else: return (n,'f')

 my_group = group(vn,vl)
 S = 0.0
 for (n,l), count in config.items():
  other_group = group(n,l)
  same = count-1 if (n==vn and l==vl) else count
  if other_group == my_group:
   contrib = 0.30 if (vn==1 and vl==0) else 0.35
   S += same * contrib
  else:
   if my_group[1] == 'sp':
    if n < vn:
     contrib = 0.85 if n == vn-1 else 1.00
    elif n == vn and other_group[1] in ('d','f'):
     contrib = 0.85
    else:
     contrib = 0.0
   elif my_group[1] == 'd':
    if n < vn: contrib = 1.00
    elif n == vn: contrib = 1.00 if other_group[1]=='sp' else 0.0
    else: contrib = 0.0
   elif my_group[1] == 'f':
    if n < vn: contrib = 1.00
    elif n == vn: contrib = 1.00 if other_group[1] in ('sp','d') else 0.0
    else: contrib = 0.0
   S += same * contrib
 Z_eff = Z - S
 d_eff = vn / Z_eff if Z_eff > 0 else None
 return d_eff

def chi_from_d(d_eff):
 """电负性 χ = 1.516 / d_eff"""
 if d_eff is None or d_eff <= 0:
  return None
 return 1.516 / d_eff

def t0(r):
 """基准隧穿强度 t0(r) kJ/mol"""
 return 738.57 * np.exp(-0.013586 * r)

def f_ion_ese(Z_A, Z_B):
 """深度空间离子性"""
 dA, dB = slater_zeff(Z_A), slater_zeff(Z_B)
 if dA is None or dB is None:
  return None
 return 1.0 - np.exp(-2 * 0.75 * abs(dA - dB))

def f_ion_pauling(chi_A, chi_B):
 """鲍林离子性"""
 if chi_A is None or chi_B is None:
  return None
 return 1.0 - np.exp(-abs(chi_A - chi_B)**2 / 4)
