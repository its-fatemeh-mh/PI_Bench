# PIBench analysis: task labeling and paper figures

This repository has the data, labels and code behind the task analysis in the paper *How Well Do Benchmarks Evaluate LLMs' Use for Personal Health Informatics?* It covers paper Figures 3 to 6.

The work has three steps:

```
1. LABEL                       2. COUNT (by hand)                 3. PLOT
labeling/                      paper_figures/data/                paper_figures/scripts/ -> figures/

prompts C, D, E  ─┐
                  ├─> labeled task  ──>  task_count.csv  ──────>  plot_task_landscape.py  ->  Fig. 3
per-benchmark  ───┘    files             scope_mapping.csv  ──┐
spreadsheets           (+ manual         correlation_mapping ─┼─>  plot_mapping.py        ->  Fig. 4, 5, 6
                       verification)     comparison_mapping ──┘
```

1. **Label.** Each task example of each benchmark gets a task category (prompt D). Behavior Variations tasks also get an operation and a scope (prompt E). For HealthBench, a first pass (prompt C) finds the few examples that involve personal health data. An LLM applied the prompts to large benchmarks, and every label was then checked by hand. Small benchmarks were labeled by hand.
2. **Count.** From the labeled files, two kinds of tables were built by hand:
   - `task_count.csv`: how many task examples fall into each category, per benchmark.
   - three mapping CSVs: whether each subtype is present or absent in each benchmark.
3. **Plot.** Two scripts read these tables and draw the figures. All numbers in the figures come from the CSVs. The scripts contain no hard-coded values.

## Figures

| Paper figure | Script | Input data | Output (`paper_figures/figures/`) |
|---|---|---|---|
| **Fig. 3**: task landscape | `plot_task_landscape.py` | `task_count.csv` | `task_landscape.pdf/.png` |
| Fig. 3, variant without counts | `plot_task_landscape.py --pct-only` | `task_count.csv` | `task_landscape_pct.pdf/.png` |
| **Fig. 4B**: Behavior Variations scope types | `plot_mapping.py` | `scope_mapping.csv` | `scope_mapping.pdf/.png` |
| **Fig. 5B**: Correlation Analysis subtypes | `plot_mapping.py --data data/correlation_mapping.csv` | `correlation_mapping.csv` | `correlation_mapping.pdf/.png` |
| **Fig. 6B**: Comparison reference points | `plot_mapping.py --data data/comparison_mapping.csv` | `comparison_mapping.csv` | `comparison_mapping.pdf/.png` |

Use the PDFs in LaTeX. The PNGs are previews. In the paper, Figs. 4 to 6 also have a hand-drawn panel A (the structure and example cards). Those panels are not generated here.

### Fig. 3: Landscape of benchmark tasks (`task_landscape`)

![Fig. 3: task landscape](paper_figures/figures/task_landscape.png)

### Fig. 4B: Scope types of Behavior Variations tasks (`scope_mapping`)

![Fig. 4B: scope mapping](paper_figures/figures/scope_mapping.png)

### Fig. 5B: Correlation Analysis subtypes (`correlation_mapping`)

![Fig. 5B: correlation mapping](paper_figures/figures/correlation_mapping.png)

### Fig. 6B: Comparison reference points (`comparison_mapping`)

![Fig. 6B: comparison mapping](paper_figures/figures/comparison_mapping.png)

## Repository layout

```
labeling/
  prompts/                          labeling prompts, copied from the paper appendices
    C_healthbench_inclusion.md        Appendix C: is a HealthBench example about personal health data?
    D_task_categories.md              Appendix D: which of the six task categories?
    E_behavior_variation_structure.md Appendix E: operation + scope of a Behavior Variations task
  other benchmarks/
    code to clean healthbench/      turns raw HealthBench JSONL into readable conversations
    labeled datasets/               one folder per benchmark: labeled, manually verified tasks
  lifeagentbench_labeling/          LifeAgentBench: template-based labeling, fully scripted
paper_figures/
  data/                             hand-built tables that the plots read
  scripts/                          plotting scripts
  figures/                          generated PDF + PNG
```

## Step 1: Labeling

### Prompts (`labeling/prompts/`)

| Prompt | Paper | What it labels | Used for |
|---|---|---|---|
| `C_healthbench_inclusion.md` | Appendix C | Include or exclude a HealthBench example | Filtering the 5,000 HealthBench examples |
| `D_task_categories.md` | Appendix D | One of six task categories | `task_count.csv` (Fig. 3) |
| `E_behavior_variation_structure.md` | Appendix E | Operation and scope of a Behavior Variations task | `scope_mapping.csv` (Fig. 4) |

LLM labels were checked against hand labels. The prompts were refined until category labels reached 90% accuracy on 25% of the examples, and structure labels reached 85% accuracy on 10% of the examples. After that, all labels in the files below were checked by hand.

### Labeled datasets (`labeling/other benchmarks/labeled datasets/`)

Most workbooks have a `README` sheet that explains their columns. The *Category* column in each file is the one counted in `task_count.csv`. The *Structure* column is the one used for the mapping CSVs.

| Benchmark | File(s) | What is in it | How it was labeled |
|---|---|---|---|
| CGM Speak | `Synthetic_Tasks.xlsx` | 2,470 template-generated tasks (sheet `synthetic tasks`) and the 7 templates, each mapped to a structure (sheet `Templates`) | Each template was labeled by hand. Every task inherits the label of its template. |
| CGM Speak | `real users tasks.xlsx` | 1,710 tasks built from 30 seed questions from interviews with people with diabetes (sheet `real users tasks`), and the 30 seeds mapped to structures (sheet `Seed Qs`) | Each seed was labeled by hand. Every task inherits the label of its seed. Tasks outside the six categories are marked `Not mapped`. |
| DM-Bench | `DM-Bench_Tasks.xlsx` | 15 task templates with examples and structures | By hand from the paper. The task data are not public. |
| HealthBench | `cleaned_conversations.xlsx` | All 5,000 conversations in readable form (output of `cleaning_healthbench.py`) | — |
| HealthBench | `HealthBench_labeled.xlsx` | Relevance labels: `Haiku`, `sonnet46`, final `Fatemeh double checked` (R = related, N = not related, U = unsure) and notes | Prompt C: Haiku on all examples, Sonnet on Haiku's positives, then a manual check. **3 examples kept.** |
| LLM-CGM | `LLM-CGM_Tasks.xlsx` | All 30 tasks with their structure | By hand |
| PerQA | `PerQA_workout_labeled.xlsx` | 6,123 workout-related questions (the well-being part of PerQA) with structure and operation | LLM with prompts D and E, then a manual check. `new?` marks event-relative scopes added during the check. |
| PHA | `PHA tasks.xlsx` | 12 query types with examples from the paper supplement, mapped to structures | By hand. The benchmark material is not published. |
| PHIA | `Objective_tasks.xlsx` | 4,000 objective questions broken down into structure, measure, operation, scope type, time window, threshold and ordinal filter | LLM with prompt E, then a manual check |
| PHIA | `OpenEnded_categorized.xlsm` | 172 open-ended queries with category and reasoning | LLM with prompt D, then a manual check |

LifeAgentBench is labeled separately with a reproducible script. See [LifeAgentBench labeling](#lifeagentbench-labeling) below.

## Step 2: From labels to figure data (built by hand)

### `task_count.csv` → Fig. 3

The labeled files were tallied by hand: one row per benchmark, one column per task category, with the number of task examples in each cell.

| Benchmark | Where the counts come from |
|---|---|
| CGM Speak | Synthetic tasks (per template) + real-user tasks (per seed). Tasks marked `Not mapped` are left out. |
| DM-Bench | Counts reported in the paper. Most Task 1 templates are variation questions with some comparison or correlation variants, and the number of questions per template is not reported. They are therefore counted under one category (see the `Note` column). |
| HealthBench | The 3 relevant examples (2 Preparation and Setup, 1 Advice) |
| LifeAgentBench | Totals from `lifeagentbench_labeling` (variation parts = 14,091, comparison parts = 3,398) |
| LLM-CGM | The 30 labeled tasks |
| PerQA | The workout questions |
| PHA | 50 personas counted as Advice. The other categories are `unknown`: they appear in the paper, but their counts are not reported. |
| PHIA | Objective tasks + open-ended queries |

How Fig. 3 uses this table:
- **Panel B (presence)** uses all eight benchmarks. A cell counts as present if it is greater than 0 or `unknown`.
- **Panel A (distribution)** uses only benchmarks that publish their full task data. DM-Bench and PHA are left out.

### Mapping CSVs → Figs. 4, 5, 6

Each mapping CSV has one row per subtype and one column per benchmark. A cell records whether that subtype appears in at least one labeled task of the benchmark.

| File | Rows (subtypes) | Taken from | Figure |
|---|---|---|---|
| `scope_mapping.csv` | Global, Time window, Threshold, Ordinal, Event-relative | Scope part of the Behavior Variations structure labels (prompt E) | Fig. 4B |
| `correlation_mapping.csv` | Two measures (concurrent / delayed), Measure–named time, Measure–event | Correlation Analysis structure labels | Fig. 5B |
| `comparison_mapping.csv` | Temporal, Categorical, External | Comparison structure labels | Fig. 6B |

Cell values (capitalization does not matter):

| Value | Meaning | Drawn as |
|---|---|---|
| `yes` | subtype observed | filled circle |
| `no` | category present, subtype not observed | open circle |
| `N/A` or blank | benchmark has no tasks in this category | gray square / dash |

## Step 3: Re-run

```bash
pip install -r requirements.txt   # pandas, openpyxl, matplotlib, numpy

# LifeAgentBench labels -> results workbook
cd labeling/lifeagentbench_labeling
python build_workbook.py

# figures
cd ../../paper_figures
python scripts/plot_task_landscape.py                               # Fig. 3  task_landscape
python scripts/plot_task_landscape.py --pct-only                    # Fig. 3  variant: task_landscape_pct
python scripts/plot_mapping.py                                      # Fig. 4B scope_mapping
python scripts/plot_mapping.py --data data/correlation_mapping.csv  # Fig. 5B correlation_mapping
python scripts/plot_mapping.py --data data/comparison_mapping.csv   # Fig. 6B comparison_mapping
```

All outputs are overwritten, and the results are the same on every run. Panel A of Fig. 3 uses a linear x-axis by default. `--scale log` or `--scale sqrt` gives the other options.

To rebuild the readable HealthBench conversations:

1. Download the HealthBench dataset (5,000 examples, about 60 MB) from OpenAI's [simple-evals](https://github.com/openai/simple-evals) repository: [`2025-05-07-06-14-12_oss_eval.jsonl`](https://openaipublic.blob.core.windows.net/simple-evals/healthbench/2025-05-07-06-14-12_oss_eval.jsonl).
2. Save it as `labeling/other benchmarks/code to clean healthbench/healthbench.jsonl`. This file is not in the repository because of its size; it is listed in `.gitignore`.
3. Run `python cleaning_healthbench.py` in that folder. It writes `cleaned_conversations.csv`.

## LifeAgentBench labeling

**Goal:** count the comparison parts and variation parts of every LifeAgentBench question. These counts fill the LifeAgentBench row of `task_count.csv`. LifeAgentBench questions often ask several things at once, so each separate ask (*part*) is counted on its own. For example, "how much higher was my step count than the previous day, and which food did I eat most?" counts as one comparison and one variation.

```
labeling/lifeagentbench_labeling/
  data/              raw questions: nc, ta, fq, as, cq (columns: activity, Query, Answer)
  labels.csv         hand labels, one row per template
  build_workbook.py  builds the results workbook from data/ + labels.csv
  results/           lifeagentbench_templates_labeled.xlsx (final result)
```

**Logic** (`build_workbook.py`):

1. **Templates.** Many questions are the same question with a different user, date, measure, food, activity or number. These details are replaced with slots (`[USER]`, `[DATE]`, `[MEASURE]`, `[FOOD]`, `[NUM]` ...). Questions with the same normalized text share a template. The template id `tid` is `T` plus the first 8 characters of the MD5 hash of that text, so it stays the same across runs.
2. **Labels.** Each template was read with its example questions and split into parts. Each part was labeled by hand and stored in `labels.csv` (`set, template_no, tid, parts, reason`):
   - **comparison**: compares data to *one* reference point (vs. the previous day or week, "A or B", "how many more X than Y").
   - **variation**: everything else (lookups, totals, averages, highest/lowest, most common category, counts over days, long trends).
3. **Template counts.** Each template gets `comp_parts` (number of comparison parts) and `var_parts` (number of variation parts).
4. **Per question.** Each question takes its template's counts. The totals below are these counts summed over all questions.

The full labeling rules are in the workbook sheet `Labeling_prompt`. The script stops with an error if a template has no label, or if `labels.csv` has a tid that no question uses.

**Results** (`results/lifeagentbench_templates_labeled.xlsx`; sheets `README`, `Labeling_prompt`, `<SET>_templates`, `<SET>_rows`):

| Set | Questions | Templates | Variation parts | Comparison parts |
|---|---:|---:|---:|---:|
| NC | 2,735 | 127 | 2,261 | 1,314 |
| TA | 2,811 | 121 | 1,431 | 2,084 |
| FQ | 2,121 | 85 | 3,789 | 0 |
| AS | 2,725 | 118 | 3,545 | 0 |
| CQ | 3,065 | 129 | 3,065 | 0 |
| **Total** | **13,457** | **580** | **14,091** | **3,398** |
