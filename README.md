# PIBench analysis: paper figures and LifeAgentBench labeling

Code, data and results behind the PIBench paper figures and the LifeAgentBench question labeling.

```
paper_figures/            figures for the paper
  data/                   input tables (one CSV per figure)
  scripts/                plotting scripts
  figures/                generated PDF (for LaTeX) + PNG preview
lifeagentbench_labeling/  comparison / variation labels for LifeAgentBench
  data/                   raw questions: nc, ta, fq, as, cq (columns: activity, Query, Answer)
  labels.csv              hand labels, one row per template
  build_workbook.py       builds the results workbook from data/ + labels.csv
  results/                lifeagentbench_templates_labeled.xlsx (final result)
```

## Setup

```bash
pip install -r requirements.txt   # pandas, openpyxl, matplotlib, numpy
```

## Re-run everything

```bash
cd lifeagentbench_labeling
python build_workbook.py

cd ../paper_figures
python scripts/plot_mapping.py                                      # scope_mapping
python scripts/plot_mapping.py --data data/correlation_mapping.csv  # correlation_mapping
python scripts/plot_mapping.py --data data/comparison_mapping.csv   # comparison_mapping
python scripts/plot_task_landscape.py                               # task_landscape
python scripts/plot_task_landscape.py --pct-only                    # task_landscape_pct
```

All outputs are overwritten and are deterministic.

## LifeAgentBench labeling

**Goal:** label every LifeAgentBench question as *comparison*, *variation* or *mixed*, and count comparison and variation parts. These counts feed the LifeAgentBench row of `paper_figures/data/task_count.csv`.

**Logic** (`build_workbook.py`):

1. **Templates.** Many questions are the same question with a different user, date, measure, food, activity or number. These details are replaced with slots (`[USER]`, `[DATE]`, `[MEASURE]`, `[FOOD]`, `[NUM]` ...). Questions with the same normalized text share a template. Template id `tid` = `T` + first 8 characters of the MD5 of that text, so it is stable across runs.
2. **Labels.** Each template was read with its example questions and split into *parts* (separate asks). Each part was labeled by hand and stored in `labels.csv` (`set, template_no, tid, parts, reason`):
   - **comparison**: compares data to *one* reference point (vs. the previous day or week, "A or B", "how many more X than Y").
   - **variation**: everything else (lookups, totals, averages, highest/lowest, most common category, counts over days, long trends).
3. **Template label.** All parts comparison → `comparison`; all variation → `variation`; both → `mixed`.
4. **Per question.** Each question inherits its template's label, `var_parts` and `comp_parts`.

The full labeling rules are in the workbook sheet `Labeling_prompt`. The script stops with an error if a template has no label or `labels.csv` has a tid that no question uses.

**Results** (`results/lifeagentbench_templates_labeled.xlsx`; sheets `README`, `Labeling_prompt`, `<SET>_templates`, `<SET>_rows`):

| Set | Questions | Templates | comparison | variation | mixed | Variation parts | Comparison parts |
|---|---:|---:|---:|---:|---:|---:|---:|
| NC | 2,735 | 127 | 954 | 1,661 | 120 | 2,261 | 1,314 |
| TA | 2,811 | 121 | 1,380 | 1,431 | 0 | 1,431 | 2,084 |
| FQ | 2,121 | 85 | 0 | 2,121 | 0 | 3,789 | 0 |
| AS | 2,725 | 118 | 0 | 2,725 | 0 | 3,545 | 0 |
| CQ | 3,065 | 129 | 0 | 3,065 | 0 | 3,065 | 0 |
| **Total** | **13,457** | **580** | 2,334 | 11,003 | 120 | **14,091** | **3,398** |

## Paper figures

| Script | Data | Figure | Shows |
|---|---|---|---|
| `plot_mapping.py` | `scope_mapping.csv` | `scope_mapping` | Which scope types each benchmark supports |
| `plot_mapping.py --data ...` | `correlation_mapping.csv` | `correlation_mapping` | Which correlation types each benchmark supports |
| `plot_mapping.py --data ...` | `comparison_mapping.csv` | `comparison_mapping` | Which comparison types each benchmark supports |
| `plot_task_landscape.py` | `task_count.csv` | `task_landscape` | (A) share of task examples per task structure, (B) which structures appear in each benchmark |
| `plot_task_landscape.py --pct-only` | `task_count.csv` | `task_landscape_pct` | Same, percentages only |

Panel A uses a linear x-axis (default). `--scale log` or `--scale sqrt` gives other axis options.

**Data formats**

- Mapping CSVs: one row per type, one column per benchmark; cells `yes` (filled circle), `no` (open circle), `N/A` or blank (dash), any capitalization.
- `task_count.csv`: number of task examples per task structure and benchmark. Panel A uses only benchmarks with published task distributions (DM-Bench and PHA are excluded). Panel B uses all eight; `unknown` counts as observed. The LifeAgentBench row comes from the labeling above (variation parts = 14,091, comparison parts = 3,398).
