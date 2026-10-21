#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
plot_msd_localmc_pbc.py

批量读取合并后的 PBC local MC MMSD 文件，自动生成三类图：

1) 固定 (M, tau, gamma)，比较不同 p   → fig_byP/
2) 固定 (p, tau, gamma)，比较不同 M   → fig_byM/
3) 固定 (M, p, gamma)，比较不同 tau   → fig_byTau/

兼容文件名示例（C++ localmc_pbc_cpp 输出，merge 后）：
    MMSD_localmc_pbc_M200_p0.400_modemedium_tau1000_gamma1.txt

用法：
    cd outputs_dynamic_mu/mmsd_all_localmc_pbc
    python plot_msd_localmc_pbc_cpp.py "MMSD_localmc_pbc_M*.txt"
"""

import argparse
import glob
import os
import re
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ============================================================
# 文件名解析
# ============================================================

FNAME_RE = re.compile(
    r"^(?:MMSD|EMSD)_localmc_pbc_"
    r"M(?P<M>\d+)_"
    r"p(?P<p>[0-9]+(?:\.[0-9]+)?)_"
    r"mode(?P<mode>[A-Za-z0-9_]+)_"
    r"tau(?P<tau>[0-9]+(?:\.[0-9]+)?)_"
    r"gamma(?P<gamma>[0-9]+(?:\.[0-9]+)?)"
    r"\.txt$"
)


def parse_filename(path):
    base = os.path.basename(path)
    m = FNAME_RE.match(base)
    if not m:
        raise ValueError("文件名不符合规则: %s" % base)

    info = m.groupdict()
    info["M"] = int(info["M"])
    info["p"] = float(info["p"])
    info["tau"] = float(info["tau"])
    info["gamma"] = float(info["gamma"])
    info["path"] = path
    return info


def load_msd_file(path):
    data = np.loadtxt(path, comments="#")
    if data.ndim == 1:
        data = data[None, :]
    t = data[:, 0]
    # MMSD 合并文件第2列为 msd_avg；兼容只有2列的旧格式
    msd = data[:, 1]
    return t, msd


def get_distinct_colors(n_lines):
    if n_lines <= 20:
        return plt.cm.tab20(np.linspace(0, 1, n_lines))
    return plt.cm.gist_ncar(np.linspace(0, 1, n_lines))


def tau_to_str(tau):
    if abs(tau - round(tau)) < 1e-12:
        return str(int(round(tau)))
    return "%g" % tau


def gamma_to_str(gamma):
    if abs(gamma - round(gamma)) < 1e-12:
        return str(int(round(gamma)))
    return "%g" % gamma


def p_to_str(p):
    return ("%.3f" % p).replace(".", "p")


# ============================================================
# 图 1：固定 (M, tau, gamma)，比较不同 p
# ============================================================

def plot_by_p(file_infos, out_root="."):
    out_dir = os.path.join(out_root, "fig_byP")
    os.makedirs(out_dir, exist_ok=True)

    groups = defaultdict(list)
    for info in file_infos:
        key = (info["M"], info["tau"], info["gamma"])
        groups[key].append(info)

    print("[info] byP: 共 %d 组" % len(groups))

    for (M, tau, gamma), infos in sorted(groups.items()):
        infos = sorted(infos, key=lambda x: x["p"])
        if len(infos) < 2:
            continue

        colors = get_distinct_colors(len(infos))
        plt.figure(figsize=(7.5, 5.5))

        for i, info in enumerate(infos):
            t, msd = load_msd_file(info["path"])
            plt.plot(t, msd, color=colors[i], lw=1.8, label="p=%.3f" % info["p"])

        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel("time")
        plt.ylabel("MSD")
        plt.title("MSD (PBC local MC) | M=%d, tau=%s, gamma=%s | vary p"
                  % (M, tau_to_str(tau), gamma_to_str(gamma)))
        plt.grid(True, which="both", ls=":", alpha=0.4)
        plt.legend(loc="best", fontsize=8)

        fname = os.path.join(
            out_dir,
            "msd_pbc_localmc_M%d_tau%s_gamma%s_byP.png"
            % (M, tau_to_str(tau), gamma_to_str(gamma))
        )
        plt.tight_layout()
        plt.savefig(fname, dpi=200)
        plt.close()
        print("[ok] 保存图:", fname)


# ============================================================
# 图 2：固定 (p, tau, gamma)，比较不同 M
# ============================================================

def plot_by_M(file_infos, out_root="."):
    out_dir = os.path.join(out_root, "fig_byM")
    os.makedirs(out_dir, exist_ok=True)

    groups = defaultdict(list)
    for info in file_infos:
        key = (info["p"], info["tau"], info["gamma"])
        groups[key].append(info)

    print("[info] byM: 共 %d 组" % len(groups))

    for (p, tau, gamma), infos in sorted(groups.items()):
        infos = sorted(infos, key=lambda x: x["M"])
        if len(infos) < 2:
            continue

        colors = get_distinct_colors(len(infos))
        plt.figure(figsize=(7.5, 5.5))

        for i, info in enumerate(infos):
            t, msd = load_msd_file(info["path"])
            plt.plot(t, msd, color=colors[i], lw=1.8, label="M=%d" % info["M"])

        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel("time")
        plt.ylabel("MSD")
        plt.title("MSD (PBC local MC) | p=%.3f, tau=%s, gamma=%s | vary M"
                  % (p, tau_to_str(tau), gamma_to_str(gamma)))
        plt.grid(True, which="both", ls=":", alpha=0.4)
        plt.legend(loc="best", fontsize=8)

        fname = os.path.join(
            out_dir,
            "msd_pbc_localmc_p%s_tau%s_gamma%s_byM.png"
            % (p_to_str(p), tau_to_str(tau), gamma_to_str(gamma))
        )
        plt.tight_layout()
        plt.savefig(fname, dpi=200)
        plt.close()
        print("[ok] 保存图:", fname)


# ============================================================
# 图 3：固定 (M, p, gamma)，比较不同 tau
# ============================================================

def plot_by_tau(file_infos, out_root="."):
    out_dir = os.path.join(out_root, "fig_byTau")
    os.makedirs(out_dir, exist_ok=True)

    groups = defaultdict(list)
    for info in file_infos:
        key = (info["M"], info["p"], info["gamma"])
        groups[key].append(info)

    print("[info] byTau: 共 %d 组" % len(groups))

    for (M, p, gamma), infos in sorted(groups.items()):
        infos = sorted(infos, key=lambda x: x["tau"])
        if len(infos) < 2:
            continue

        colors = get_distinct_colors(len(infos))
        plt.figure(figsize=(7.5, 5.5))

        for i, info in enumerate(infos):
            t, msd = load_msd_file(info["path"])
            plt.plot(
                t, msd,
                color=colors[i],
                lw=1.8,
                label="tau=%s" % tau_to_str(info["tau"])
            )

        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel("time")
        plt.ylabel("MSD")
        plt.title("MSD (PBC local MC) | M=%d, p=%.3f, gamma=%s | vary tau"
                  % (M, p, gamma_to_str(gamma)))
        plt.grid(True, which="both", ls=":", alpha=0.4)
        plt.legend(loc="best", fontsize=8)

        fname = os.path.join(
            out_dir,
            "msd_pbc_localmc_M%d_p%s_gamma%s_byTau.png"
            % (M, p_to_str(p), gamma_to_str(gamma))
        )
        plt.tight_layout()
        plt.savefig(fname, dpi=200)
        plt.close()
        print("[ok] 保存图:", fname)


# ============================================================
# 主程序
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="批量绘制 PBC local MC MSD 分类图（忽略 mode）"
    )
    parser.add_argument(
        "pattern",
        help="例如 'MSD_mu_pbc_localmc_M*.txt'（注意加引号）"
    )
    parser.add_argument(
        "--out_dir",
        default=".",
        help="输出根目录（默认当前目录）"
    )
    args = parser.parse_args()

    paths = sorted(glob.glob(args.pattern))
    if not paths:
        print("[error] 没有匹配到任何文件:", args.pattern)
        return

    # 跳过 alpha 文件和单次 run 文件
    paths = [p for p in paths if "_alpha_" not in os.path.basename(p)]
    import re as _re
    paths = [p for p in paths if not _re.search(r"_run\d+\.txt$", os.path.basename(p))]

    file_infos = []
    for path in paths:
        try:
            info = parse_filename(path)
            file_infos.append(info)
        except ValueError:
            print("[warn] 跳过无法识别命名的文件:", path)

    if not file_infos:
        print("[error] 没有任何符合命名规则的 MSD 文件")
        return

    if not os.path.isdir(args.out_dir):
        os.makedirs(args.out_dir)

    print("[info] 最终载入 %d 个 MSD 文件" % len(file_infos))

    plot_by_p(file_infos, out_root=args.out_dir)
    plot_by_M(file_infos, out_root=args.out_dir)
    plot_by_tau(file_infos, out_root=args.out_dir)

    print("[info] 全部完成。")


if __name__ == "__main__":
    main()
