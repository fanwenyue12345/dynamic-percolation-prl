# From Static Cluster Geometry to Dynamic Escape in Renewing Percolation Networks

This repository is the durable research record for the project *From Static
Cluster Geometry to Dynamic Escape in Renewing Percolation Networks*.  It holds
the code, numerical evidence, theory notes, and manuscript-ready material used
to study transport and escape in renewing percolation networks.

The workflow is designed so that a later reader can trace every scientific
claim from a final figure or table back to its saved numerical data, analysis
script, configuration, and task record.  Theoretical predictions are
hypotheses to test, not conclusions to confirm.

## 当前进度 / Current progress — 2026-10-12

从[中文入口](docs/discussions/START_HERE_ZH.md)接续；完整回顾见
[十月进度与研究脉络](docs/discussions/2026-10-12_PROGRESS_REPORT_ZH.md)，
证据级别与本地资料缺口见[来源登记](docs/discussions/evidence/2026-10-12/README.md)。

九tau首次逃逸、大小与平均等待分析，9月21日B/R位移分解，9月23日门控逃逸，
以及十月泄漏修正后的四模型复验均已有报告。恢复窗中逃逸位移选择b是最有效的
单项修正；含e模型的长时失效同时保留。约3.37%是单tau恢复窗口的条件预测误差，
不是全时间、跨参数或仅由p/tau给出的预测。

本次只同步进度与交接，不重跑实验、不改稿、不自动启动下一轮任务。
本地完成报告不等于所有原始数据/脚本已经上传或被本次独立验证。
当前状态见[PROGRAM_STATE](docs/planning/PROGRAM_STATE.md)；历史状态已原样归档。

## 讨论存档 / Cross-conversation context

换聊天窗口或暂时搁置后，从 [中文讨论入口](docs/discussions/START_HERE_ZH.md) 开始。
[2026-09-15 研究讨论存档](docs/discussions/2026-09-15_RESEARCH_DISCUSSION_ARCHIVE_ZH.md)
记录当前可见讨论中的研究目标、推导路线、纠错、用户要求和未决事项；它是结构化整理，不是逐字聊天导出或新实验结果。

Reading the archive does not authorize new experiments or resume the previous
autonomous research workflow. For the latest scientific evidence and task
status, follow the planning and experiment references provided by the entry.

## Repository layout

```text
manuscript/                 Current manuscript source and manuscript figures
experiments/                Complete records for individual numerical tasks
results/                    Validated, organized scientific results
paper_assets/               Manuscript-approved final figures and tables only
scripts/                    Reusable simulation, analysis, and utility scripts
configs/                    Reusable simulation and analysis configurations
docs/                       Theory notes, workflow documentation, and standards
reference_material/         Previous papers and other reference material
```

`experiments/` is the primary task log.  Each numerical task uses a distinct,
monotonically numbered directory, for example:

```text
experiments/
  T001_static_cluster_baseline/
  T002_renewal_time_sweep/
  T003_escape_time_validation/
```

The identifier is permanent: do not reuse a task number for a different
question.  Keep task-specific scripts, configurations, processed data, figures,
tables, logs, and a README together in that directory.  Put broadly reusable
code in `scripts/` and reusable parameter sets in `configs/`, while recording
the exact versions used by each task.

## Research workflow and reproducibility

Before an expensive calculation, perform a small sanity check that exercises
the model, observables, boundary conditions, and output path.  Separate plotting
from expensive simulation whenever practical.  Save the numerical inputs needed
to regenerate each final figure; a figure is not reproducible if it can only be
recreated from a manually edited image or an undocumented interactive session.

Every task directory must contain a `README.md` that records:

- the scientific question and hypothesis;
- method and precise model/measurement definitions;
- all relevant parameters, seeds, system sizes, and configurations;
- exact commands needed to reproduce the calculation and analysis;
- outputs produced, including data and figure locations;
- the main numerical result and its interpretation;
- limitations, uncertainties, checks, and unresolved questions.

Never silently change boundary conditions, normalization conventions, update
rules, or observable definitions.  Such a change creates a new documented
comparison condition or task, even if the resulting scripts look similar.

See [the user guide](docs/USER_GUIDE.md) for the task-level procedure.

## Data and manuscript protection

- Never overwrite raw data.  Preserve the original acquisition output and
  create separately named processed data or derived tables.
- Never delete previous scientific results without explicit instruction.
- Do not modify `manuscript/` unless the task explicitly requests manuscript
  editing.
- Do not modify `reference_material/previous_paper/`.
- `results/` is for validated, organized outputs accompanied by enough metadata
  to identify their source task and method.
- `paper_assets/` is reserved for final figures and tables explicitly approved
  for manuscript use.  Do not place exploratory plots or unapproved outputs
  there.

## Figure standards

All scientific figures must follow the applicable contracts in
[`docs/figure_style/`](docs/figure_style/README.md).  Start with
`PLOT_STYLE_GUIDE.md` for publication-wide styling.  Apply
`FIGURE_CONTRACT.md` to manuscript MSD/alpha figures, and apply
`FIT_FIGURE_CONTRACT.md` when the figure's theoretical-fit scope requires it.
Those contracts are authoritative for their covered figures; do not alter data,
physical definitions, ranges, or aspect ratios merely to restyle a plot.

## Completing a task

A numerical task is complete only when its record, reproducibility commands,
outputs, and interpretation are saved under its `experiments/TXXX_*` directory.
The completion report must concisely state the task, what was done, main result,
files created, reproduction commands, scientific interpretation, and open
questions.  Report limitations honestly; validation evidence and a negative
result are both useful research outcomes.
