# pbc_mc — 动态 μ 格子随机游走（周期边界 + 局部 MC）

## 物理背景

模拟**动态渗流格子**（dynamic bond percolation）上粒子的随机游走。
格子以速率 `1/τ` 局部 MC 刷新（每步翻转 `M²×2/τ` 条随机键），
粒子在当前键状态的连通格子上做随机跳动。

研究目标：`α_eff(t)` = 局部扩散指数 $\langle r^2 \rangle \propto t^\alpha$

- `p < p_c`（亚临界）：静态格子 `α_eff` 先降至谷底后回升
- 有限 `τ` 时谷底被填补，谷底深度/位置随 `τ` 演化
- `τ=0`（全动态）：正常扩散 `α=1`

---

## 文件结构

```
pbc_mc/
├── CMakeLists.txt / CMakePresets.json  # 编译配置（gnu-linux / intel-linux）
├── build.sh                            # 一键编译脚本
├── requirements.txt                    # Python 依赖
│
├── src/
│   └── main_localmc_pbc.cpp            # C++ 模拟主程序
│
├── cluster/                            # SLURM 集群脚本
│   ├── localmc_pbc.sub                 # batch 脚本（每次一个参数组合）
│   └── submit_valley_study.sh          # 批量提交（p×τ 扫描 + 自动后处理）
│
├── scripts/                            # Python 后处理 / 画图
│   ├── merge_mmsd_localmc_pbc_cpp.py   # 合并 EMSD/MMSD run 文件（取平均）
│   ├── alfa_localmc_pbc_cpp.py         # 计算 α_eff(t)（滑动 log-log 拟合）
│   ├── plot_msd_localmc_pbc_cpp.py     # 画 MSD 曲线
│   ├── plot_alpha_localmc_pbc_cpp.py   # 画 α_eff(t) 曲线
│   ├── aggregate_plot_gs_localmc_pbc.py# 聚合多起点 Gs(r,t) + 画图
│   ├── plot_gs_compare_p_tau.py        # 跨 p/τ 对比 Gs(r,t)
│   └── plot_real_directional_gs.py     # 画 x/y 方向 Gs
│
└── data/                               # 运行输出（默认目录，已 gitignore）
    └── outputs_dynamic_mu_moredata/
        └── post_gs_localmc_pbc/
            ├── tables/                 # 聚合后的 Gs 统计表
            └── plots/                  # Gs(r,t) 图
```

---

## 输出数据

所有运行结果写入 `data/`（默认根目录 `data/outputs_dynamic_mu_moredata/`，已在
`.gitignore` 中排除，不入库）。用下面的 SLURM 工作流生成，后处理产物结构如下：

| 路径 | 内容 |
|------|------|
| `tables/*.Gs_summary.txt` | 每个参数组合的 Gs(r,t) 摘要（bin 数、run 数、归一化、MSD） |
| `tables/*.Gs_stats.txt` | 聚合后逐 bin 明细（lag、bin 中心/边界、概率质量、格点壳层面积、每位 Gs），可直接重绘 |
| `plots/*_gs_loglog.png` | 各参数组合的 Gs(r,t) log-log 图 |
| `plots/compare/` | 跨 p/τ 对比图 |

文件名编码参数，例：`Gs_localmc_pbc_M200_p0.500_modetau10000_tau10000_gamma1.*`
表示 M=200、p=0.5、τ=10000、γ=1。

---

## 编译

```bash
bash build.sh          # GNU g++，-O3 -march=native
bash build.sh intel    # Intel oneAPI，-O3 -xHost -no-prec-div
bash build.sh clean    # 删除 build/ 目录
```

二进制输出：`build/gnu-linux/localmc_pbc` 或 `build/intel-linux/localmc_pbc`

## Python 环境

后处理与画图脚本依赖 `numpy`、`matplotlib`、`pandas`：

```bash
pip install -r requirements.txt
```

---

## 主程序参数

```
./build/gnu-linux/localmc_pbc --m M --p P --tau TAU --gamma G --run RUN [options]
```

| 参数 | 说明 | 默认 |
|------|------|------|
| `--m M` | 格子尺寸（M×M） | 必填 |
| `--p P` | 键概率 | 必填 |
| `--tau TAU` | MC 刷新间隔；`0` = 每步全刷新，`≥1e8` ≈ 静态 | 必填 |
| `--gamma G` | MC 速率因子 | 必填 |
| `--run N` | run 编号（对应 `SLURM_ARRAY_TASK_ID`） | 必填 |
| `--runs-dir DIR` | 输出根目录 | `./outputs_dynamic_mu` |
| `--max-time T` | 总模拟步数 | `100000000`（1e8）|
| `--n-particles N` | 粒子数 | `1000` |
| `--linear-cutoff C` | 线性段上界（之后对数采样） | `256` |
| `--log-samples S` | 对数区采样点数 | `800` |
| `--no-emsd` | 关闭 ensemble MSD（从 t=0 跑） | 默认开启 |
| `--do-mmsd` | 开启多起点 MMSD | 默认关闭 |
| `--do-gs` | 开启多起点 Gs(r,t) | 默认关闭 |
| `--gs-rmax-factor F` | rmax(lag) = F×lag^E | `5.0` |
| `--gs-rmax-exp E` | 指数 E；亚临界近 p_c 建议用 α/2 | `0.5` |
| `--gs-log-bins` | Gs 使用对数间距 bin（覆盖大 t 小 r） | 默认关闭 |
| `--gs-rmin R` | 对数 bin 起始半径 | `0.5` |

### 输出目录（自动创建于 `runs-dir/` 下）

| 子目录 | 内容 |
|--------|------|
| `msd_all_localmc_pbc_alfa/` | ensemble MSD（从 t=0）run 文件 |
| `mmsd_all_localmc_pbc/` | 多起点时间平均 MMSD run 文件 |
| `gs_all_localmc_pbc/` | 多起点 Gs(r,t) run 文件 |

---

## SLURM 工作流

### 1. 批量提交

```bash
bash cluster/submit_valley_study.sh              # 使用默认参数
N_RUNS=4 DRY_RUN=1 bash cluster/submit_valley_study.sh   # dry-run 测试
```

主要可调环境变量：

| 变量 | 说明 | 默认 |
|------|------|------|
| `N_RUNS` | 每个参数组合的 run 数量 | `20` |
| `BATCH_SIZE` | 每个 sbatch 内的 run 数 | `2` |
| `MAX_TIME` | 总步数 | `1000000000` |
| `N_PARTICLES` | 粒子数 | `4000` |
| `M` | 格子尺寸 | `200` |
| `RUNS_DIR` | 输出根目录 | `data/outputs_dynamic_mu_moredata` |
| `P_VALUES` | 空格分隔的 p 值列表 | 见脚本注释 |
| `TAU_VALUES` | 空格分隔的 τ 值列表 | 见脚本注释 |
| `DO_GS` | 开启多起点 Gs 计算 | `1` |
| `DO_MMSD` / `DO_EMSD` | 开启 MMSD / EMSD | `0` |
| `GS_LOG_BINS` | 对数 bin | `1` |
| `GS_RMAX_FACTOR` / `GS_RMAX_EXP` | rmax 参数 | `5.0` / `0.5` |
| `WRITE_GS_STATS` | 保存逐 bin `Gs_stats.txt` 明细表 | `0` |
| `DRY_RUN` | 只打印不提交 | `0` |
| `AUTO_POSTPROCESS` | 全部完成后自动后处理 | `1` |

提交会按 `p × τ` 所有组合循环，每组按 `BATCH_SIZE` 分割成多个 `sbatch --array` 任务。

### 2. 自动后处理（`AUTO_POSTPROCESS=1`）

所有模拟 job 完成（`afterok` 依赖）后，自动提交一个后处理 job：

1. **合并 EMSD run 文件** → `merge_mmsd_localmc_pbc_cpp.py --mode emsd`
2. **合并 MMSD run 文件** → `merge_mmsd_localmc_pbc_cpp.py --mode mmsd`
3. 若 `DO_GS=1`：**聚合多起点 Gs** → `aggregate_plot_gs_localmc_pbc.py`；默认保留原始 run 文件，并写出可重绘的逐 bin 统计表。

---

## 后处理脚本

### `merge_mmsd_localmc_pbc_cpp.py`

将同参数的所有 `_runN.txt` 文件平均合并为单一文件。

```bash
python scripts/merge_mmsd_localmc_pbc_cpp.py              # 合并 EMSD（默认）
python scripts/merge_mmsd_localmc_pbc_cpp.py --mode mmsd  # 合并 MMSD
python scripts/merge_mmsd_localmc_pbc_cpp.py --keep       # 保留原始 run 文件
```

### `alfa_localmc_pbc_cpp.py`

对合并后的 MSD/MMSD 文件做局部 log-log 滑动窗口拟合，输出 `α_eff(t)`。

```bash
cd data/outputs_dynamic_mu_moredata/msd_all_localmc_pbc_alfa
python ../../../scripts/alfa_localmc_pbc_cpp.py "MSD_mu_pbc_localmc_M*_p*.txt"

cd data/outputs_dynamic_mu_moredata/mmsd_all_localmc_pbc
python ../../../scripts/alfa_localmc_pbc_cpp.py "MMSD_localmc_pbc_M*_p*.txt"
```

### `aggregate_plot_gs_localmc_pbc.py`

聚合多起点 Gs(r,t) run 文件，使用混合格点/连续归一化，输出统计表格和图片。

```bash
python scripts/aggregate_plot_gs_localmc_pbc.py \
    "data/outputs_dynamic_mu_moredata/gs_all_localmc_pbc/Gs_*.txt" \
    --outdir data/outputs_dynamic_mu_moredata/post_gs_localmc_pbc \
    [--cleanup] [--write-stats]
```

输出：
- `post_gs_localmc_pbc/tables/*.Gs_stats.txt` — 每个 lag 的 Gs(r,t) 逐 bin 明细（仅 `--write-stats` 时生成）
- `post_gs_localmc_pbc/tables/*.Gs_summary.txt` — 摘要（bin 数、run 数、归一化）
- `post_gs_localmc_pbc/plots/*.png` — Gs(r,t) 图

自动提交脚本默认会写出 `Gs_stats.txt` 并保留原始 `Gs_*.txt`。只有明确设置
`CLEANUP_GS_RUNS=1` 才会在聚合成功后删除原始 run 文件。若 raw 文件已清理，可直接
由 stats 重绘：

```bash
python scripts/aggregate_plot_gs_localmc_pbc.py \
    "data/outputs_dynamic_mu_moredata/post_gs_localmc_pbc/tables/*.Gs_stats.txt" \
    --replot-stats \
    --outdir data/outputs_dynamic_mu_moredata/post_gs_localmc_pbc
```

### `plot_gs_compare_p_tau.py`

读取聚合后的 `*.Gs_stats.txt`，在三个匹配的 lag 时间上叠加对比不同 `p` / `τ`的 Gs(r,t) 曲线（颜色区分 t，线型区分数据集）。

### `plot_real_directional_gs.py`

画实测的 x/y 方向自 van Hove 函数（不做径向投影/各向同性平均，零计数 bin 留空）。

---

## Gs 归一化方案（混合格点/连续）

bin 面积使用**混合归一化**，解决两个问题：

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 小 r 振荡 | bin 宽 < 1 格距，连续面积 π·r·Δr 误差大 | r ≤ 1500 用格点计数（枚举整数点对） |
| 大 t 无数据 | 均匀 bin 时 rmax≫r_典型，第一个 bin 为空 | 改用对数间距 bin（`--gs-log-bins`） |

对数 bin 的 bin 边界由相邻 center 之比的变异系数自动判断并重建，均匀/对数 bin 均适用同一套归一化代码。

C++ 主程序已直接按格点壳层计数归一化 Gs（header 标记 `normalization=per_site_lattice`），聚合脚本按标记反推概率质量；无标记的旧文件仍按连续面积处理，向后兼容。

---

## 典型运行示例

```bash
# 单次测试（本地）
./build/gnu-linux/localmc_pbc \
    --m 200 --p 0.49 --tau 10000 --gamma 1 --run 1 \
    --max-time 1000000 --n-particles 500 \
    --do-gs --gs-log-bins --no-emsd

# 集群提交（p_c 附近谷底研究）
bash cluster/submit_valley_study.sh

# 手动后处理
python scripts/merge_mmsd_localmc_pbc_cpp.py
python scripts/aggregate_plot_gs_localmc_pbc.py \
    "data/outputs_dynamic_mu_moredata/gs_all_localmc_pbc/Gs_*.txt" \
    --outdir data/outputs_dynamic_mu_moredata/post_gs --cleanup
```

---

## 许可证

本项目采用 [MIT License](LICENSE)。
