# PIBench analysis: task labeling and paper figures

This repository holds the labeled benchmark tasks, the labeling prompts, the data tables and the plotting code behind Figures 3 to 6 of the paper *How Well Do Benchmarks Evaluate LLMs' Use for Personal Health Informatics?*

## Repository contents

```
labeling/
  prompts/                       prompts used to label task examples
  other benchmarks/
    labeled datasets/            labeled, manually verified tasks, one folder per benchmark
    code to clean healthbench/   script that turns raw HealthBench data into readable conversations
  lifeagentbench_labeling/       LifeAgentBench labels, built by a script (see below)
paper_figures/
  data/                          tables the figures are drawn from
  scripts/                       plotting scripts
  figures/                       generated figures (PDF for LaTeX, PNG preview)
```

- **`labeling/prompts/`**
  - `task_categories.md` assigns each task example one of the six task categories.
  - `behavior_variation_structure.md` labels the operation and scope of Behavior Variations tasks.
  - `healthbench_inclusion.md` selects the HealthBench examples that involve personal health data.

  An LLM applied these prompts, and every label was checked by hand.
- **`labeling/other benchmarks/labeled datasets/`** has the labeled tasks of CGM Speak, DM-Bench, HealthBench, LLM-CGM, PerQA, PHA and PHIA. Each task (or template) has its task category and structure. Most workbooks have a `README` sheet that explains their columns.
- **`paper_figures/data/task_count.csv`** gives the number of task examples per task category for each benchmark. It shows how tasks are distributed across categories, and it was counted from the labeled files.
- **`paper_figures/data/*_mapping.csv`** record whether each subtype appears in each benchmark. They were built from the structure labels in the labeled files:
  - `scope_mapping.csv`: scope types of Behavior Variations tasks (global, time window, threshold, ordinal, event-relative).
  - `correlation_mapping.csv`: correlation types (two measures concurrent or delayed, measure–named time, measure–event).
  - `comparison_mapping.csv`: comparison reference points (temporal, categorical, external).

  Cells are `yes` (observed), `no` (not observed) or `N/A` (the benchmark has no tasks in that category).

## Figures

| Paper figure | Script | Data | Output |
|---|---|---|---|
| Fig. 3: task landscape | `plot_task_landscape.py` | `task_count.csv` | `task_landscape` |
| Fig. 3, variant without counts | `plot_task_landscape.py --pct-only` | `task_count.csv` | `task_landscape_pct` |
| Fig. 4: Behavior Variations scope types | `plot_mapping.py` | `scope_mapping.csv` | `scope_mapping` |
| Fig. 5: correlation types | `plot_mapping.py --data data/correlation_mapping.csv` | `correlation_mapping.csv` | `correlation_mapping` |
| Fig. 6: comparison reference points | `plot_mapping.py --data data/comparison_mapping.csv` | `comparison_mapping.csv` | `comparison_mapping` |

In Fig. 3, the presence panel covers all eight benchmarks (`unknown` counts as present). The distribution panel leaves out DM-Bench and PHA, because their full task data are not public.

### Fig. 3: Task landscape

![Fig. 3: task landscape](paper_figures/figures/task_landscape.png)

### Fig. 4: Scope types of Behavior Variations tasks

![Fig. 4: scope mapping](paper_figures/figures/scope_mapping.png)

### Fig. 5: Correlation types

![Fig. 5: correlation mapping](paper_figures/figures/correlation_mapping.png)

### Fig. 6: Comparison reference points

![Fig. 6: comparison mapping](paper_figures/figures/comparison_mapping.png)

## Re-run

```bash
pip install -r requirements.txt   # pandas, openpyxl, matplotlib, numpy

cd labeling/lifeagentbench_labeling
python build_workbook.py

cd ../../paper_figures
python scripts/plot_task_landscape.py                               # Fig. 3
python scripts/plot_task_landscape.py --pct-only                    # Fig. 3, variant without counts
python scripts/plot_mapping.py                                      # Fig. 4
python scripts/plot_mapping.py --data data/correlation_mapping.csv  # Fig. 5
python scripts/plot_mapping.py --data data/comparison_mapping.csv   # Fig. 6
```

All outputs are overwritten, and the results are the same on every run.

**HealthBench raw data.** The raw file (about 60 MB) is not in the repository. To rebuild `cleaned_conversations`:

1. Download [`2025-05-07-06-14-12_oss_eval.jsonl`](https://openaipublic.blob.core.windows.net/simple-evals/healthbench/2025-05-07-06-14-12_oss_eval.jsonl) from OpenAI's [simple-evals](https://github.com/openai/simple-evals).
2. Save it as `healthbench.jsonl` in `labeling/other benchmarks/code to clean healthbench/`.
3. Run `python cleaning_healthbench.py` in that folder.

## LifeAgentBench labeling

LifeAgentBench questions often ask several things at once. Each separate ask (*part*) is counted as either a comparison or a variation. For example, "how much higher was my step count than the previous day, and which food did I eat most?" counts as one comparison and one variation. These counts fill the LifeAgentBench row of `task_count.csv`.

- **Templates.** Questions that differ only in user, date, measure, food, activity or number share a template. The script replaces these details with slots such as `[USER]` and `[DATE]`. Each template gets a stable id: `T` plus the first 8 characters of the MD5 hash of its text.
- **Labels.** Each template was split into parts and labeled by hand in `labels.csv`.
  - **comparison** compares data to one reference point (vs. the previous day or week, "A or B", "how many more X than Y").
  - **variation** is everything else (lookups, totals, averages, highest/lowest, most common, counts, trends).
- **Counts.** Each question takes its template's counts. `build_workbook.py` writes the result to `results/lifeagentbench_templates_labeled.xlsx`. The full rules are in that workbook's `Labeling_prompt` sheet.

| Set | Questions | Templates | Variation parts | Comparison parts |
|---|---:|---:|---:|---:|
| NC | 2,735 | 127 | 2,261 | 1,314 |
| TA | 2,811 | 121 | 1,431 | 2,084 |
| FQ | 2,121 | 85 | 3,789 | 0 |
| AS | 2,725 | 118 | 3,545 | 0 |
| CQ | 3,065 | 129 | 3,065 | 0 |
| **Total** | **13,457** | **580** | **14,091** | **3,398** |
