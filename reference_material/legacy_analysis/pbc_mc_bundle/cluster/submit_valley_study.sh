#!/bin/bash
# submit_valley_study.sh
# =====================================================================
# 专门研究 p_c 附近 alpha_eff "谷底" 随 tau 的演化
#
# 物理背景：
#   静态格子 (tau=inf) 在 p 略低于 p_c=0.500 时，alpha_eff(t) 有一个谷底
#   （先随 t 下降至 ~0.3-0.5，再回升）。动态刷新 (tau 有限) 填补谷底，
#   谷底深度和位置随 tau 变化。
#
# p 扫描:  0.488 0.490 0.492 0.494 0.496 0.498 0.500  (7个值)
# tau 扫描: 100000001(静态) 100000 10000 3000 1000    (5个值)
#   共 7×5 = 35 个 combo，每 combo N_RUNS=20 个 run
#   每 BATCH_SIZE=2 个 run 提交一个独立 sbatch array job (--array=i-j)
#   共 35×10 = 350 个 sbatch 提交
#
# 用法:
#   cd /path/to/localmc_pbc_cpp
#   bash submit_valley_study.sh               # 使用默认参数
#   N_RUNS=4 bash submit_valley_study.sh      # 测试：每个 combo 只跑 4 run
#   DRY_RUN=1 bash submit_valley_study.sh     # dry-run：只打印，不提交
#
# 可通过环境变量覆盖的参数:
#   N_RUNS          每个 combo 的总 run 数量         (default: 20)
#   BATCH_SIZE      每个 sbatch 提交的 run 数        (default: 2)
#   MAX_TIME        模拟总步数                        (default: 1000000000)
#   N_PARTICLES     粒子数                           (default: 2000)
#   M               格子尺寸                         (default: 200)
#   RUNS_DIR        输出根目录                        (default: ./outputs_dynamic_mu)
#   SLURM_PARTITION 集群分区                         (default: long)
#   SLURM_TIME      单个 sbatch 时间上限             (default: 7-00:00:00)
#   AUTO_POSTPROCESS 完成后自动 merge (0/1)           (default: 1)
#   WRITE_GS_STATS  保留可重绘的逐 bin Gs 表 (0/1)     (default: 1)
#   CLEANUP_GS_RUNS 删除原始 Gs run 文件 (0/1)         (default: 0)
#   PYTHON_BIN      Python 解释器路径                 (default: python3)
#   DRY_RUN         设为 1 时只打印不提交             (default: 0)

set -euo pipefail
SCRIPT_DIR="$(realpath "$(dirname "$0")")"
REPO_ROOT="$(realpath "${SCRIPT_DIR}/..")"
cd "${REPO_ROOT}"   # ensure SLURM_SUBMIT_DIR resolves to repo root (build/ lives here)

# ======================================================================
# 参数
# ======================================================================
N_RUNS=${N_RUNS:-40}
BATCH_SIZE=${BATCH_SIZE:-1}         # 每组 2 个 run = 1 个独立 sbatch
MAX_TIME=${MAX_TIME:-1000000000}      # 1e9 步
N_PARTICLES=${N_PARTICLES:-500}
LINEAR_CUTOFF=${LINEAR_CUTOFF:-256}
LOG_SAMPLES=${LOG_SAMPLES:-4000}
M_VALUES=${M_VALUES:-"200"}
RUNS_DIR=${RUNS_DIR:-"${REPO_ROOT}/data/outputs_dynamic_mu_moredata"}
SLURM_PARTITION=${SLURM_PARTITION:-long}
SLURM_TIME=${SLURM_TIME:-7-00:00:00}
AUTO_POSTPROCESS=${AUTO_POSTPROCESS:-1}
PYTHON_BIN=${PYTHON_BIN:-python3}
DRY_RUN=${DRY_RUN:-0}
GAMMA=1

# ── p 值：p_c 附近谷底研究 ──
P_VALUES="0.380 0.500"

# ── tau 值：静态 + 9 个动态尺度（对数均匀覆盖 1e2 ~ 1e6）──
# 100000000 = 本扫描中最慢的有限刷新
# 1000000 = 1e6  ← 新增，覆盖 chi~1 的关键转变区
# 500000  = 5e5
# 100000  = 1e5
# 30000   = 3e4
# 10000   = 1e4
# 3000    = 3e3
# 1000    = 1e3
# 300     = 3e2
# 100     = 1e2
# 0       = 静态极限 (tau = 0)
TAU_VALUES="100000000 1000000 500000 100000 30000 10000 3000 1000 300 100 0"

# ── 可选输出开关 ──
DO_GS=${DO_GS:-1}           # 多起点 van Hove G_s(r,t)
DO_MMSD=${DO_MMSD:-0}       # 多起点 MMSD
DO_EMSD=${DO_EMSD:-0}       # 单起点 MSD（无 Gs 分布，--no-emsd 关闭）
GS_RMAX_FACTOR=${GS_RMAX_FACTOR:-5.0}    # rmax(lag)=factor*lag^exp
GS_RMAX_EXP=${GS_RMAX_EXP:-0.5}          # 0.5=正常扩散; 近p_c用~alpha/2
GS_N_ORIGINS=${GS_N_ORIGINS:-100000}     # 每个 lag 最大 origin 数（默认10000→100000，减小噪声）
GS_N_LAGS=${GS_N_LAGS:-50}              # 多起点 Gs 的 lag 数量（默认30→50）
GS_MAX_LIVE=${GS_MAX_LIVE:-80}          # 每 lag 最多同时存活快照数（默认50→80）
GS_LOG_BINS=${GS_LOG_BINS:-1}       # 1=对数bin(覆盖大t小r), 0=均匀bin
WRITE_GS_STATS=${WRITE_GS_STATS:-1} # 1=保存逐bin Gs_stats.txt，支持日后重绘
CLEANUP_GS_RUNS=${CLEANUP_GS_RUNS:-0} # 1=聚合成功后删除原始 Gs run 文件

# ======================================================================
# 检查
# ======================================================================
SUB_SCRIPT="${SCRIPT_DIR}/localmc_pbc.sub"
if [ ! -f "${SUB_SCRIPT}" ]; then
    echo "[error] localmc_pbc.sub not found: ${SUB_SCRIPT}" >&2
    exit 1
fi
mkdir -p "${RUNS_DIR}"

# ======================================================================
# 统计
# ======================================================================
n_m=$(echo ${M_VALUES} | wc -w | tr -d ' ')
n_p=$(echo ${P_VALUES} | wc -w | tr -d ' ')
n_tau=$(echo ${TAU_VALUES} | wc -w | tr -d ' ')
n_combos=$(( n_m * n_p * n_tau ))
# 每个 combo 的 batch 数（向上取整）
n_batches=$(( (N_RUNS + BATCH_SIZE - 1) / BATCH_SIZE ))
total_sbatch=$(( n_combos * n_batches ))

echo "========================================================"
echo "  submit_valley_study.sh — alpha谷底 tau扫描"
echo "========================================================"
echo "  M values    : ${M_VALUES}"
echo "  p values    : ${P_VALUES}"
echo "  tau values  : ${TAU_VALUES}"
echo "  combos      : ${n_combos}  (${n_m} M × ${n_p} p × ${n_tau} tau)"
echo "  N_RUNS      : ${N_RUNS}  per combo"
echo "  BATCH_SIZE  : ${BATCH_SIZE}  runs per sbatch"
echo "  batches     : ${n_batches}  per combo"
echo "  total sbatch: ${total_sbatch}"
echo "  MAX_TIME    : ${MAX_TIME}"
echo "  N_PARTICLES : ${N_PARTICLES}"
echo "  RUNS_DIR    : ${RUNS_DIR}"
echo "  DO_GS: ${DO_GS}  DO_MMSD: ${DO_MMSD}  DO_EMSD: ${DO_EMSD}"
echo "  GS rmax     : factor=${GS_RMAX_FACTOR}  exp=${GS_RMAX_EXP}  log_bins=${GS_LOG_BINS}"
echo "  GS stats    : origins=${GS_N_ORIGINS}  lags=${GS_N_LAGS}  max_live=${GS_MAX_LIVE}"
echo "  GS detail   : write_stats=${WRITE_GS_STATS}"
echo "  partition   : ${SLURM_PARTITION}  time: ${SLURM_TIME}"
if [ "${DRY_RUN}" = "1" ]; then
    echo "  *** DRY RUN MODE — 不实际提交 ***"
fi
echo "========================================================"
echo ""

# ======================================================================
# 提交循环
# ======================================================================
submitted_job_ids=()
n_submitted=0

for M in ${M_VALUES}; do
for tau in ${TAU_VALUES}; do
    mode_name="tau${tau}"

    for p in ${P_VALUES}; do

        echo "--- M=${M}, p=${p}, tau=${tau} (${n_batches} batches × ${BATCH_SIZE} runs) ---"

        batch_num=0
        run_start=1

        while [ ${run_start} -le ${N_RUNS} ]; do
            run_end=$(( run_start + BATCH_SIZE - 1 ))
            if [ ${run_end} -gt ${N_RUNS} ]; then
                run_end=${N_RUNS}
            fi
            batch_num=$(( batch_num + 1 ))

            job_name="valley-M${M}-p${p}-tau${tau}-b${batch_num}"
            log_prefix="${RUNS_DIR}/logs/${job_name}"
            mkdir -p "${RUNS_DIR}/logs"

            echo "  batch ${batch_num}: runs ${run_start}-${run_end}  job=${job_name}"

            if [ "${DRY_RUN}" = "1" ]; then
                echo "  [dry-run] sbatch --array=${run_start}-${run_end} ..."
            else
                sbatch_out=$(sbatch \
                    --array="${run_start}-${run_end}" \
                    --export=ALL,repo_root=${REPO_ROOT},m=${M},p=${p},mode=${mode_name},tau=${tau},gamma=${GAMMA},runs_dir=${RUNS_DIR},max_time=${MAX_TIME},n_particles=${N_PARTICLES},linear_cutoff=${LINEAR_CUTOFF},log_samples=${LOG_SAMPLES},do_gs=${DO_GS},do_mmsd=${DO_MMSD},do_emsd=${DO_EMSD},gs_rmax_factor=${GS_RMAX_FACTOR},gs_rmax_exp=${GS_RMAX_EXP},gs_log_bins=${GS_LOG_BINS},gs_n_origins=${GS_N_ORIGINS},gs_n_lags=${GS_N_LAGS},gs_max_live=${GS_MAX_LIVE} \
                    -J "${job_name}" \
                    -p "${SLURM_PARTITION}" \
                    -t "${SLURM_TIME}" \
                    -o "${log_prefix}.%A_%a.out" \
                    -e "${log_prefix}.%A_%a.err" \
                    "${SUB_SCRIPT}")

                echo "    -> ${sbatch_out}"
                jid=$(echo "${sbatch_out}" | awk '{print $NF}')
                if [[ "${jid}" =~ ^[0-9]+$ ]]; then
                    submitted_job_ids+=("${jid}")
                fi
                n_submitted=$(( n_submitted + 1 ))
            fi

            run_start=$(( run_end + 1 ))
        done

    done
done
done  # M loop

# ======================================================================
# 自动后处理
# ======================================================================
if [ "${AUTO_POSTPROCESS}" = "1" ] && [ "${DRY_RUN}" != "1" ] && [ ${#submitted_job_ids[@]} -gt 0 ]; then
    dep=$(IFS=:; echo "${submitted_job_ids[*]}")
    POST_SCRIPT="${REPO_ROOT}/scripts/merge_mmsd_localmc_pbc_cpp.py"

    echo ""
    echo "[post] submitting merge job after all ${#submitted_job_ids[@]} jobs complete"
    echo "[post] dependency: afterok:${dep}"

    sbatch \
        --dependency="afterok:${dep}" \
        -J "valley-post-merge" \
        -p "${SLURM_PARTITION}" \
        -t "02:00:00" \
        -o "${RUNS_DIR}/logs/post_merge.%j.out" \
        -e "${RUNS_DIR}/logs/post_merge.%j.err" \
        --wrap "
set -euo pipefail
cd '${REPO_ROOT}'
echo '[post] merging EMSD run files at \$(date)'
${PYTHON_BIN} '${POST_SCRIPT}' --mode emsd
echo '[post] merging MMSD run files at \$(date)'
${PYTHON_BIN} '${POST_SCRIPT}' --mode mmsd
if [ '${DO_GS}' = '1' ]; then
    echo '[post] aggregating Gs at \$(date)'
    gs_stats_flag='--no-stats'
    if [ '${WRITE_GS_STATS}' = '1' ]; then
        gs_stats_flag='--write-stats'
    fi
    cleanup_gs_flag=''
    if [ '${CLEANUP_GS_RUNS}' = '1' ]; then
        cleanup_gs_flag='--cleanup'
    fi
    ${PYTHON_BIN} '${REPO_ROOT}/scripts/aggregate_plot_gs_localmc_pbc.py' \
        '${RUNS_DIR}/gs_all_localmc_pbc/Gs_*.txt' \
        --outdir '${RUNS_DIR}/post_gs_localmc_pbc' \
        \${gs_stats_flag} \
        \${cleanup_gs_flag}
fi
echo '[post] done at \$(date)'
"
fi

# ======================================================================
# 总结
# ======================================================================
echo ""
if [ "${DRY_RUN}" = "1" ]; then
    echo "=== DRY RUN 完成：共会提交 ${total_sbatch} 个 sbatch ==="
else
    echo "=== 提交完成：共 ${n_submitted} 个 sbatch ==="
    if [ ${#submitted_job_ids[@]} -gt 0 ]; then
        echo "    Job IDs: ${submitted_job_ids[*]}"
    fi
fi
