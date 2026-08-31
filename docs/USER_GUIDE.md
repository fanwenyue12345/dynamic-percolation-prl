# Research workflow user guide

This guide defines the working procedure for numerical research tasks in this
repository.  Its purpose is reproducibility: another researcher should be able
to identify what was tested, regenerate the outputs, and judge the limits of
the result without relying on private working memory.

## 1. Start a task

Create one directory per research task under `experiments/`, using the next
available permanent identifier and a short descriptive suffix:

```text
experiments/T001_static_cluster_baseline/
experiments/T002_renewal_time_sweep/
experiments/T003_escape_time_validation/
```

Do not reuse or renumber task IDs.  A task directory should normally contain:

```text
README.md             Scientific record and reproduction instructions
configs/              Task-specific, versioned configurations
scripts/              Task-specific run and analysis scripts
raw_data/             Immutable copies or references to raw outputs
processed_data/       Derived data, tables, and fit inputs
figures/              Reproducible diagnostic and result figures
tables/               Derived numerical tables
logs/                 Run logs, environment notes, and validation records
```

Use the repository-level `scripts/` and `configs/` directories for components
shared across tasks.  The task README must identify the exact configuration and
script revision used, whether it is local or reusable.

## 2. Define and validate the calculation

Write down the scientific question and a falsifiable hypothesis before treating
a prediction as established.  Specify the model, boundary conditions, update
rules, normalization, observables, and fitting or measurement definitions.
Changes to any of these scientifically meaningful definitions must be explicit
and documented; they must never be introduced silently.

Run a small sanity check before a costly parameter sweep.  Verify at minimum
that the code runs, parameters are read as intended, outputs are saved to the
expected task directory, and basic limiting behavior is plausible.  Keep the
check and its outcome in the task record.  When feasible, run simulation and
plotting in separate scripts so figures can be regenerated from saved data
without rerunning an expensive calculation.

## 3. Preserve data and control destinations

Raw data are immutable: never overwrite them.  Make new, named derived files
for cleaning, averaging, fitting, or unit conversion, and record their input
data and transformation.  Do not delete prior scientific results without
explicit instruction.

Use destinations according to their role:

| Location | Allowed content |
| --- | --- |
| `experiments/TXXX_*/` | Complete working record for one task |
| `results/` | Validated, organized results with source-task provenance |
| `paper_assets/` | Final figures/tables explicitly approved for manuscript use |
| `manuscript/` | Manuscript source and figures; edit only when explicitly requested |
| `reference_material/previous_paper/` | Read-only previous-paper material; never modify |

Exploratory and unapproved plots belong in the task directory, not in
`paper_assets/`.  A transfer to `results/` does not itself grant approval to
place material in `paper_assets/`.

## 4. Apply figure contracts

Before making, redrawing, or restyling a scientific plot, consult the contracts
under `docs/figure_style/`:

1. `PLOT_STYLE_GUIDE.md` supplies general publication plotting rules, including
   sizing, typography, axes, legends, and export checks.
2. `FIGURE_CONTRACT.md` supplies manuscript MSD/alpha figure rules.
3. `FIT_FIGURE_CONTRACT.md` supplies the additional contract for its covered
   theoretical-fit figure scope.

Use every contract that applies to the intended figure.  The contracts govern
presentation and documented figure-specific conventions; they do not authorize
changing source data, physical definitions, axis ranges, or aspect ratios.
Save the numerical data and source script that generate every final figure, and
export the required publication and review formats as specified by the
applicable contract.

## 5. Document and report completion

Each `experiments/TXXX_*/README.md` must include the following sections:

1. Scientific question
2. Hypothesis
3. Method and definitions
4. Parameters and computational environment
5. Exact reproduction commands
6. Outputs and their locations
7. Main numerical result
8. Interpretation
9. Limitations, uncertainties, and open questions

The commands must be executable from a stated repository location and identify
all required configuration, input data, and analysis steps.  If exact
reproduction depends on a random seed, software version, hardware constraint,
or external dataset, state it plainly.

At handoff, report: the task ID and title; what was done; the main result; files
created or updated; exact reproduction commands; scientific interpretation; and
open questions.  State failed checks, limitations, or uncertainty rather than
omitting them.  The task is ready for later manuscript work only when the saved
record supports the stated conclusion.
