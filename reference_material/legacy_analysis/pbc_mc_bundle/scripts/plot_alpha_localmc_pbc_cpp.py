#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
plot_alpha_localmc_pbc.py

读取 *_alpha_avg.txt 文件（来自 alfa_localmc_pbc_cpp.py 处理 MMSD 文件），
按"固定其余参数，只比较一个参数"画图：

1) 固定 (M, tau, gamma)，比较不同 p     → fig_byP/
2) 固定 (p, tau, gamma)，比较不同 M     → fig_byM/
3) 固定 (M, p, gamma)，比较不同 tau     → fig_byTau/
4) 固定 (M, p, tau, gamma)，比较不同 mode → fig_byMode/

适配文件名示例（C++ MMSD 来源）：
    MMSD_localmc_pbc_M200_p0.400_modemedium_tau1000_gamma1_alpha_avg.txt

用法：
    cd outputs_dynamic_mu/mmsd_all_localmc_pbc
    python plot_alpha_localmc_pbc_cpp.py "MMSD_*_alpha_avg.txt" --out_dir alpha_figs
"""

import argparse
import glob
import os
import re

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb


# ============================================================
# 文件名解析
# ============================================================

def parse_file_info(path):
    base = os.path.basename(path)

    full_match = re.search(
        r"_M(?P<M>\d+)_p(?P<p>[0-9]+(?:\.[0-9]+)?)"
        r"_mode(?P<mode>[A-Za-z0-9]+)"
        r"(?:_tau(?P<tau>\d+))?"
        r"(?:_gamma(?P<gamma>[0-9]+(?:\.[0-9]+)?))?"
        r"_alpha_(?:avg|all)\.txt$",
        base
    )

    if full_match:
        gd = full_match.groupdict()
        M = int(gd["M"])
        p = float(gd["p"])
        mode = gd["mode"]
        tau = int(gd["tau"]) if gd["tau"] is not None else None
        gamma = float(gd["gamma"]) if gd["gamma"] is not None else None
        return M, p, mode, tau, gamma

    basic_match = re.search(
        r"_M(?P<M>\d+)_p(?P<p>[0-9]+(?:\.[0-9]+)?)_alpha_(?:avg|all)\.txt$",
        base
    )
    if basic_match:
        gd = basic_match.groupdict()
        return int(gd["M"]), float(gd["p"]), None, None, None

    raise ValueError("无法从文件名解析: %s" % base)


# ============================================================
# 读取 alpha 文件
# ============================================================

def load_alpha_file(path):
    data = np.loadtxt(path, comments="#")
    if data.ndim == 1:
        data = data[None, :]
    return data[:, 0], data[:, 1]


# ============================================================
# 颜色
# ============================================================

def get_distinct_colors(n):
    if n <= 0:
        return []
    golden_ratio = 0.618033988749895
    hues = [(i * golden_ratio) % 1.0 for i in range(n)]
    colors = []
    for i, h in enumerate(hues):
        s = 0.75 if (i % 2 == 0) else 0.90
        v = 0.90 if (i % 3 == 0) else 0.75
        colors.append(hsv_to_rgb([h, s, v]))
    return colors


# ============================================================
# 数据收集
# ============================================================

def collect_data(file_list):
    data = {}
    set_M, set_p, set_mode, set_tau, set_gamma = set(), set(), set(), set(), set()

    for path in file_list:
        try:
            M, p, mode, tau, gamma = parse_file_info(path)
        except ValueError:
            print("[warn] 跳过文件（命名不符合规则）:", path)
            continue

        t, alpha = load_alpha_file(path)
        key = (M, p, mode, tau, gamma)
        data[key] = {"t": t, "alpha": alpha, "path": path}

        set_M.add(M); set_p.add(p); set_mode.add(mode)
        set_tau.add(tau); set_gamma.add(gamma)

    all_M = sorted([x for x in set_M if x is not None])
    all_p = sorted([x for x in set_p if x is not None])
    all_mode = sorted([x for x in set_mode if x is not None])
    all_tau = sorted([x for x in set_tau if x is not None])
    all_gamma = sorted([x for x in set_gamma if x is not None])

    return data, all_M, all_p, all_mode, all_tau, all_gamma


# ============================================================
# 工具
# ============================================================

def p_to_str(p):
    return ("%.3f" % p).replace(".", "p")

def gamma_to_str(g):
    if g is None:
        return "None"
    return str(g).replace(".", "p")

def basic_style():
    plt.xlabel("time")
    plt.ylabel(r"$\alpha_{\mathrm{eff}}(t)$")
    plt.grid(True, which="both", ls=":", alpha=0.4)


# ============================================================
# 1) 固定 (M, tau, gamma)，比较不同 p（忽略 mode）
# ============================================================

def plot_by_p(data, all_M, all_p, all_mode, all_tau, all_gamma, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for M in all_M:
        for tau in all_tau:
            for gamma in all_gamma:
                curves = []
                for p in all_p:
                    for mode in all_mode:
                        key = (M, p, mode, tau, gamma)
                        if key in data:
                            curves.append((p, mode, data[key]))
                if len(curves) < 2:
                    continue

                plt.figure(figsize=(7, 5))
                colors = get_distinct_colors(len(curves))
                for i, (p, mode, d) in enumerate(curves):
                    plt.semilogx(d["t"], d["alpha"], color=colors[i],
                                 label=f"p={p:.3f} ({mode})")
                basic_style()
                plt.title(r"$\alpha_{\mathrm{eff}}$ (PBC local MC) M=%d, tau=%s" % (M, str(tau)))
                plt.legend(fontsize=7)
                fname = os.path.join(out_dir,
                    f"alpha_pbc_M{M}_tau{tau}_gamma{gamma_to_str(gamma)}_byP.png")
                plt.tight_layout(); plt.savefig(fname, dpi=200); plt.close()
                print("[ok] 保存图:", fname)


# ============================================================
# 2) 固定 (p, tau, gamma)，比较不同 M
# ============================================================

def plot_by_M(data, all_M, all_p, all_mode, all_tau, all_gamma, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for p in all_p:
        for tau in all_tau:
            for gamma in all_gamma:
                curves = []
                for M in all_M:
                    for mode in all_mode:
                        key = (M, p, mode, tau, gamma)
                        if key in data:
                            curves.append((M, mode, data[key]))
                if len(curves) < 2:
                    continue

                plt.figure(figsize=(7, 5))
                colors = get_distinct_colors(len(curves))
                for i, (M, mode, d) in enumerate(curves):
                    plt.semilogx(d["t"], d["alpha"], color=colors[i],
                                 label=f"M={M} ({mode})")
                basic_style()
                plt.title(r"$\alpha_{\mathrm{eff}}$ (PBC local MC) p=%.3f, tau=%s" % (p, str(tau)))
                plt.legend(fontsize=7)
                fname = os.path.join(out_dir,
                    f"alpha_pbc_p{p_to_str(p)}_tau{tau}_gamma{gamma_to_str(gamma)}_byM.png")
                plt.tight_layout(); plt.savefig(fname, dpi=200); plt.close()
                print("[ok] 保存图:", fname)


# ============================================================
# 3) 固定 (M, p, gamma)，比较不同 tau
# ============================================================

def plot_by_tau(data, all_M, all_p, all_mode, all_tau, all_gamma, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for M in all_M:
        for p in all_p:
            for gamma in all_gamma:
                curves = []
                for tau in all_tau:
                    for mode in all_mode:
                        key = (M, p, mode, tau, gamma)
                        if key in data:
                            curves.append((tau, mode, data[key]))
                if len(curves) < 2:
                    continue

                plt.figure(figsize=(7, 5))
                colors = get_distinct_colors(len(curves))
                for i, (tau, mode, d) in enumerate(curves):
                    plt.semilogx(d["t"], d["alpha"], color=colors[i],
                                 label=f"tau={tau} ({mode})")
                basic_style()
                plt.title(r"$\alpha_{\mathrm{eff}}$ (PBC local MC) M=%d, p=%.3f" % (M, p))
                plt.legend(fontsize=7)
                fname = os.path.join(out_dir,
                    f"alpha_pbc_M{M}_p{p_to_str(p)}_gamma{gamma_to_str(gamma)}_byTau.png")
                plt.tight_layout(); plt.savefig(fname, dpi=200); plt.close()
                print("[ok] 保存图:", fname)


# ============================================================
# 4) 固定 (M, p, tau, gamma)，比较不同 mode
# ============================================================

def plot_by_mode(data, all_M, all_p, all_mode, all_tau, all_gamma, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for M in all_M:
        for p in all_p:
            for tau in all_tau:
                for gamma in all_gamma:
                    curves = []
                    for mode in all_mode:
                        key = (M, p, mode, tau, gamma)
                        if key in data:
                            curves.append((mode, data[key]))
                    if len(curves) < 2:
                        continue

                    plt.figure(figsize=(7, 5))
                    colors = get_distinct_colors(len(curves))
                    for i, (mode, d) in enumerate(curves):
                        plt.semilogx(d["t"], d["alpha"], color=colors[i],
                                     label=f"mode={mode}")
                    basic_style()
                    plt.title(r"$\alpha_{\mathrm{eff}}$ (PBC local MC) M=%d, p=%.3f, tau=%s"
                              % (M, p, str(tau)))
                    plt.legend(fontsize=7)
                    fname = os.path.join(out_dir,
                        f"alpha_pbc_M{M}_p{p:.3f}_tau{tau}_gamma{gamma_to_str(gamma)}_byMode.png")
                    plt.tight_layout(); plt.savefig(fname, dpi=200); plt.close()
                    print("[ok] 保存图:", fname)


# ============================================================
# main
# ============================================================

def main():
    ap = argparse.ArgumentParser(
        description="PBC local MC: 从 *_alpha_all.txt 画 alpha_eff(t) 分类对比图"
    )
    ap.add_argument("pattern", help="例如 'MSD_*_alpha_all.txt'")
    ap.add_argument("--out_dir", default=".", help="图片输出根目录")
    args = ap.parse_args()

    paths = sorted(glob.glob(args.pattern))
    if not paths:
        print("[error] 没有匹配到文件:", repr(args.pattern))
        return

    print("[info] 找到 %d 个 alpha_all 文件" % len(paths))

    data, all_M, all_p, all_mode, all_tau, all_gamma = collect_data(paths)
    if not data:
        print("[error] 没有成功解析任何文件")
        return

    print("[info] M =", all_M, "  p =", all_p)
    print("[info] mode =", all_mode, "  tau =", all_tau, "  gamma =", all_gamma)

    base_out = args.out_dir
    os.makedirs(base_out, exist_ok=True)

    plot_by_p(data, all_M, all_p, all_mode, all_tau, all_gamma,
              os.path.join(base_out, "fig_byP"))
    plot_by_M(data, all_M, all_p, all_mode, all_tau, all_gamma,
              os.path.join(base_out, "fig_byM"))
    plot_by_tau(data, all_M, all_p, all_mode, all_tau, all_gamma,
                os.path.join(base_out, "fig_byTau"))
    plot_by_mode(data, all_M, all_p, all_mode, all_tau, all_gamma,
                 os.path.join(base_out, "fig_byMode"))

    print("[info] 全部完成。")


if __name__ == "__main__":
    main()
