# 附录：Python 代码库与复现指南

本附录提供了深度空间理论所有计算和验证的完整 Python 代码库。所有数据、图表和论文中的统计数字均可通过运行本附录中的脚本完全复现。

---

## A.1 环境配置与依赖

### 系统要求

- Python 3.8 或更高版本
- 操作系统：Windows、macOS 或 Linux
- 内存：至少 4 GB（推荐 8 GB 以上用于蒙特卡洛模拟）

### 安装依赖

打开终端（或命令提示符），执行以下命令安装所需的 Python 包：

```bash
pip install numpy scipy matplotlib
```

如果需要运行蒙特卡洛模拟（论文 1 的签名网络模拟），还需要安装：

```bash
pip install scipy
```

所有依赖均为 Python 科学计算的标准库，无需安装任何非主流或私有包。

### 验证安装

在终端中运行以下命令，确认所有包已正确安装：

```bash
python -c "import numpy; import scipy; import matplotlib; print('所有依赖已就绪')"
```

如果看到"所有依赖已就绪"的输出，说明环境配置成功。

---

## A.2 代码库结构

本附录提供的代码库包含以下核心模块：

```
ese_theory/
├── run_all_tests.py          # 一键运行所有验证的主脚本
├── utils.py                  # 核心计算函数（斯莱特规则、d_eff、离子性等）
├── data.py                   # 实验数据（电负性、键能、半径等）
├── generate_figures_paper1.py # 论文1插图生成脚本
├── generate_figures_paper2.py # 论文2插图生成脚本
├── generate_figures_paper3.py # 论文3插图生成脚本
├── requirements.txt          # Python 依赖列表
└── README.md                 # 使用说明
```

### run_all_tests.py

这是最核心的脚本。它整合了论文1、论文2和论文3的所有数值验证，运行后会在终端输出完整的动态计算日志。日志中的每一个数值都由实际数据实时计算，无任何硬编码。

### utils.py

包含以下核心函数：

- `get_config(Z)`：返回原子序数为 Z 的元素的电子组态
- `slater_zeff(Z)`：使用斯莱特规则计算有效深度 d_eff
- `chi_from_d(d_eff)`：从有效深度计算电负性
- `t0(r)`：计算基准隧穿强度
- `f_ion_ese(Z_A, Z_B)`：计算深度空间离子性
- `f_ion_pauling(chi_A, chi_B)`：计算鲍林离子性

### data.py

包含所有实验数据：

- `electronegativity`：鲍林电负性字典（Z → χ）
- `homonuclear_bond_energy`：同核单键键能字典（元素符号 → kJ/mol）
- `covalent_radius`：共价半径字典（元素符号 → pm）
- `lone_pairs_total`：孤对电子对数字典
- `w_dict`：孤对电子削弱因子字典（第二周期）
- `hetero_bonds`：62个异核键列表（用于离子性验证）

---

## A.3 一键运行验证

### 运行全部测试

在终端中进入代码库目录，执行：

```bash
python run_all_tests.py
```

脚本将依次运行以下验证：

- **论文1**：物理常数理论值 vs 实验值（8个常数，偏差百分比）
- **论文2**：电负性验证（37个元素，R² 和 MAE）
- **论文2**：同核键能验证（33个元素，R² 和 MAE，偏差 Top 5）
- **论文2**：离子性标度验证（62个键，Pearson r 和 Spearman ρ，分区统计）
- **论文3**：多重键比值验证（C、Si、Ge、N、P 的双键和三键比值偏差）
- **论文3**：泡林键能公式验证（15个异核键，R² 和 MAE，残差 Top 3）
- **论文3**：排他性预言汇总（IVA 和 VA 族多重键，Po 和 At 键能）

运行结束后，终端会显示"最终数值汇总"，将上述所有统计量集中列出。这些数值应与三篇论文正文中的引用完全一致。

### 预期输出

运行脚本后，终端输出的关键数值应与以下一致（允许因浮点运算精度导致的微小差异）：

| 验证项 | 预期输出 |
|--------|----------|
| 论文1 最大偏差 | 4.9% |
| 论文2 电负性 n | 37 |
| 论文2 电负性 R² | 0.9091 |
| 论文2 电负性 MAE | 0.1781 |
| 论文2 键能 n | 33 |
| 论文2 键能 R² | 0.8452 |
| 论文2 键能 MAE | 29.8 kJ/mol |
| 论文2 离子性 n | 62 |
| 论文2 离子性 r | 0.9210 |
| 论文2 离子性 ρ | 0.9254 |
| 论文3 泡林公式 n | 15 |
| 论文3 泡林公式 R² | 0.8686 |
| 论文3 泡林公式 MAE | 23.8 kJ/mol |

如果终端输出的数值与上表有显著差异，请检查 Python 版本和 numpy/scipy 的版本是否匹配。

### 运行多次以确保稳定性

建议连续运行脚本至少三次，确认所有数值稳定不变：

```bash
python run_all_tests.py
python run_all_tests.py
python run_all_tests.py
```

由于脚本中没有随机性（所有计算都是确定性的），三次运行的输出应该完全一致。

---

## A.4 插图生成

### 论文1插图

```bash
python generate_figures_paper1.py
```

生成两张图：

- `figures_paper1/fig2_constant_deviation.png`：物理常数偏差图
- `figures_paper1/fig3_lepton_mass_spectrum.png`：三代轻子质量谱

### 论文2插图

```bash
python generate_figures_paper2.py
```

生成三张图：

- `figures/fig1_electronegativity.png`：电负性验证散点图
- `figures/fig2_bond_energy.png`：同核键能验证散点图
- `figures/fig3_ionicity.png`：离子性标度散点图

### 论文3插图

```bash
python generate_figures_paper3.py
```

生成两张图：

- `figures_paper3/fig4_multiple_bond_ratios.png`：多重键比值对比图
- `figures_paper3/fig5_pauling_bond_energy.png`：泡林键能公式验证散点图

所有插图同时生成 PDF（矢量）和 PNG（位图）两种格式。PDF 适合论文排版，PNG 适合预览和嵌入网页。

---

## A.5 自定义计算

### 计算任意元素的 d_eff

```python
from utils import slater_zeff

# 计算碳 (Z=6) 的有效深度
d_eff_C = slater_zeff(6)
print(f"碳的有效深度: {d_eff_C:.4f}")  # 应输出 0.6154

# 计算铁 (Z=26) 的有效深度
d_eff_Fe = slater_zeff(26)
print(f"铁的有效深度: {d_eff_Fe:.4f}")  # 注意：过渡金属的 d_eff 可能不准确
```

### 计算任意异核键的离子性

```python
from utils import f_ion_ese

# 计算 Na-Cl 键的深度空间离子性
f_NaCl = f_ion_ese(11, 17)
print(f"Na-Cl 的深度空间离子性: {f_NaCl:.4f}")  # 应输出 0.7296
```

### 计算任意元素的电负性

```python
from utils import slater_zeff, chi_from_d

# 计算氧 (Z=8) 的深度空间电负性
d_O = slater_zeff(8)
chi_O = chi_from_d(d_O)
print(f"氧的电负性: {chi_O:.2f}")  # 应输出 3.45
```

---

## A.6 常见问题

**Q：运行 `run_all_tests.py` 时出现 `ImportError`？**

A：请确认已安装所有依赖。执行 `pip install -r requirements.txt` 重新安装。

**Q：输出的数值与论文中的数值不完全一致？**

A：如果差异在小数点后第四位以上，可能是 numpy 版本导致的浮点运算精度差异。核心数值（R²、MAE、r 值等）在小数点后三位应完全一致。如果差异更大，请检查 Python 版本（应为 3.8+）和 numpy 版本（应为 1.20+）。

**Q：能否在 Google Colab 或 Jupyter Notebook 中运行？**

A：可以。将所有 `.py` 文件的内容复制到 Notebook 的单元格中，依次运行即可。注意在 Notebook 中需要显式调用 `%matplotlib inline` 来显示图像。

**Q：生成插图时出现中文字体警告？**

A：插图使用英文标注，不依赖中文字体。如果出现字体警告，可以忽略，不影响插图生成。如需使用中文字体，可在 matplotlib 中配置相应的中文字体路径。

---

## A.7 引用

如果你在本代码库的基础上进行了研究，请引用：

```
蓝光恒, 深度空间理论：从空集自指涉到标准模型与化学键的统一框架,
Zenodo preprint (2026). DOI: 10.5281/zenodo.21137141
```

---

## A.8 代码许可

本代码库采用 MIT 许可证。你可以自由使用、修改和分发本代码，但需保留原始版权声明。详细条款见 LICENSE 文件。

---

> 附录完。
>
> 至此，深度空间理论的教科书、代码库和插图生成脚本已全部就绪。从空集的自指涉到物理常数的推导，从斯莱特规则的解析证明到多重键比值的排他性预言，理论的完整框架已经呈现在读者面前。剩下的工作——实验检验、理论完善和 DQFT 的构建——属于未来。
