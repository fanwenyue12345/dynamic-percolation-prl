#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
alfa_localmc_pbc_cpp.py

用法（传统 MSD 文件）：
  cd outputs_dynamic_mu/msd_all_localmc_pbc_alfa
  python alfa_localmc_pbc_cpp.py "MSD_mu_pbc_localmc_M*_p*.txt"

用法（多起点 MMSD 文件）：
  cd outputs_dynamic_mu/mmsd_all_localmc_pbc
  python alfa_localmc_pbc_cpp.py "MMSD_localmc_pbc_M*_p*.txt"

用途：
  对合并后的 MSD / MMSD 文件做局部 log-log 滑动窗口拟合，
  生成对应的 alpha_eff(t) 文件。

  支持的列名：MSD_all（传统）或 msd_avg（多起点）。
  时间列名：t 或 lag_time（自动识别）。

输出示例：
  输入:   MSD_mu_pbc_localmc_M500_p0.492_modeslow_tau10000_gamma1.txt
  输出:   MSD_mu_pbc_localmc_M500_p0.492_modeslow_tau10000_gamma1_alpha_all.txt

  输入:   MMSD_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1.txt
  输出:   MMSD_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1_alpha_avg.txt
"""

import argparse
import glob
import os
import numpy as np

# ================= 用户可调参数 =================

WINDOW_DECADES = 0.3
MIN_POINTS = 10
SMOOTH_WINDOW = 5


# =============== 工具：读取列名 ===============

def read_header_colnames(path):
    """读取注释行中的列名；支持 t/lag_time 作为时间列，MSD_all/msd_avg 作为 MSD 列。"""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s.startswith("#"):
                continue
            s = s.lstrip("#").strip()
            tokens = s.split()
            has_time = ("t" in tokens) or ("lag_time" in tokens)
            has_msd  = any(tok.startswith("MSD_") or tok == "msd_avg" for tok in tokens)
            if has_time and has_msd:
                return tokens
    return None


# =============== 核心：局部 log-log 拟合 + 平滑 ===============

def local_log_slope(time, msd,
                    window_decades=WINDOW_DECADES,
                    min_points=MIN_POINTS,
                    smooth_window=SMOOTH_WINDOW):
    mask = (time > 0) & (msd > 0) & np.isfinite(time) & np.isfinite(msd)
    t = time[mask]
    y = msd[mask]

    if t.size < min_points:
        return np.array([]), np.array([])

    x = np.log10(t)
    ly = np.log10(y)
    n = t.size
    alpha = np.full(n, np.nan, dtype=np.float64)

    for i in range(n):
        xc = x[i]
        left = xc - window_decades
        right = xc + window_decades
        w = (x >= left) & (x <= right)

        if np.count_nonzero(w) < min_points:
            continue

        xw = x[w]
        yw = ly[w]
        mx = xw.mean()
        my = yw.mean()
        dx = xw - mx
        dy = yw - my
        denom = np.sum(dx * dx)

        if denom <= 0:
            continue
        alpha[i] = np.sum(dx * dy) / denom

    if not np.any(np.isfinite(alpha)):
        return np.array([]), np.array([])

    finite = np.isfinite(alpha)
    idx = np.where(finite)[0]
    first, last = idx[0], idx[-1]

    for i in range(first + 1, last + 1):
        if not np.isfinite(alpha[i]):
            alpha[i] = alpha[i - 1]
    alpha[:first] = alpha[first]
    alpha[last + 1:] = alpha[last]

    if smooth_window > 1:
        k = smooth_window
        if k % 2 == 0:
            k += 1
        pad = k // 2
        alpha_pad = np.pad(alpha, pad_width=pad, mode="edge")
        kernel = np.ones(k, dtype=float) / k
        alpha_smooth = np.convolve(alpha_pad, kernel, mode="valid")
        return t, alpha_smooth
    else:
        return t, alpha


# =============== 输出单列 alpha 文件 ===============

def write_alpha_file(out_name, src_file, colname, t_eff, alpha):
    suffix = colname.replace("MSD_", "", 1)
    with open(out_name, "w", encoding="utf-8") as out:
        out.write(f"# alpha_eff(t) from {os.path.basename(src_file)}\n")
        out.write(f"# column used: {colname}\n")
        out.write(f"# suffix: {suffix}\n")
        out.write("# 1: t_eff   2: alpha_eff\n")
        for tt, aa in zip(t_eff, alpha):
            out.write(f"{tt:.6e} {aa:.6e}\n")


# =============== 主程序 ===============

def main():
    parser = argparse.ArgumentParser(
        description="对 MSD 文件中的所有 MSD_* 列自动计算 alpha_eff(t)（PBC local MC）"
    )
    parser.add_argument(
        "pattern",
        help="例如 'MSD_mu_pbc_localmc_M*_p*.txt'（注意加引号）"
    )
    args = parser.parse_args()

    file_list = sorted(glob.glob(args.pattern))
    if not file_list:
        print(f"[error] 没有找到任何文件，pattern = {args.pattern!r}")
        return

    file_list = [p for p in file_list if "_alpha_" not in os.path.basename(p)]
    # 跳过带 _runXX 后缀的单次文件
    import re
    file_list = [p for p in file_list if not re.search(r"_run\d+\.txt$", os.path.basename(p))]

    if not file_list:
        print("[error] 匹配到的全是 alpha 或 run 文件，没有需要处理的合并 MSD 文件")
        return

    print(f"[info] 找到 {len(file_list)} 个合并 MSD 文件")

    for path in file_list:
        print(f"\n[info] 处理文件: {path}")

        colnames = read_header_colnames(path)
        if colnames is None:
            print(f"[warn] {path} 没找到有效列名行，跳过")
            continue

        if "t" not in colnames and "lag_time" not in colnames:
            print(f"[warn] {path} 没有 t 或 lag_time 列，跳过")
            continue

        idx_t = colnames.index("t") if "t" in colnames else colnames.index("lag_time")
        msd_cols = [(i, name) for i, name in enumerate(colnames)
                    if name.startswith("MSD_") or name == "msd_avg"]
        if not msd_cols:
            print(f"[warn] {path} 没有任何 MSD_* 或 msd_avg 列，跳过")
            continue

        try:
            data = np.loadtxt(path)
        except Exception as e:
            print(f"[warn] {path} 读取失败: {e}")
            continue

        if data.ndim == 1:
            data = data.reshape(1, -1)

        time = data[:, idx_t]
        base = os.path.splitext(os.path.basename(path))[0]
        out_dir = os.path.dirname(path)

        for idx_msd, msd_name in msd_cols:
            msd = data[:, idx_msd]
            t_eff, alpha = local_log_slope(time, msd)

            if t_eff.size == 0:
                print(f"[warn] {path} 的列 {msd_name} 没有足够有效点，跳过")
                continue

            suffix = msd_name.lower().replace("msd_", "", 1)  # "msd_avg"→"avg", "MSD_all"→"all"
            out_name = os.path.join(out_dir, f"{base}_alpha_{suffix}.txt")
            write_alpha_file(out_name, path, msd_name, t_eff, alpha)
            print(f"[ok] 写出 {out_name}，共 {len(t_eff)} 个点")

    print("\n[info] 全部完成。")


if __name__ == "__main__":
    main()
