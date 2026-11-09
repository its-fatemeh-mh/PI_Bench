"""Rebuild results/lifeagentbench_templates_labeled.xlsx from the raw questions and the labels.

1. Group questions into templates: replace the parts that change (user, date, measure,
   food, activity, numbers ...) with slots. Same normalized text -> same template id (tid).
2. Join the hand labels from labels.csv by tid (parts, reason).
3. Derive var_parts / comp_parts / label from parts and copy them to every question.
4. Write one workbook: README, Labeling_prompt, <SET>_templates and <SET>_rows sheets.

Run from this folder:  python build_workbook.py
"""
import hashlib
import re
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
SETS = ["NC", "TA", "FQ", "AS", "CQ"]
LABELS_CSV = HERE / "labels.csv"
OUT = HERE / "results" / "lifeagentbench_templates_labeled.xlsx"

# ---------------------------------------------------------------- 1. templates
FOODS = (r"(?:cereals and legumes|vegetables and fruits|protein sources|beverages|dairy and plant-based drinks|"
         r"oils and fats|snacks and appetizers|traditional mediterranean dishes|sweets and pastries|fast food|water|"
         r"cured meats and cold cuts|infusions \(coffee and others\)|vegetables and greens|preserved \(canned or jarred\))")
ACTIVITIES = (r"\b(?:outdoor workout|martial arts|pilates|ennis|tennis|walk|bike|swim|workout|yoga|run|hike|sport|"
              r"aerobic workout|spinning|weights|elliptical|treadmill)\b")


def normalize(q):
    """Same question with different details -> same text. Order of the rules matters."""
    q = q.split("\nOutput requirement")[0].strip()
    q = re.sub(r"A4F_\d+", "[USER]", q)
    q = re.sub(r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?", "[DATE]", q)
    q = re.sub(r"\s*=\s*'[^']*'", " = [VALUE]", q)                    # food-label filters
    q = re.sub(r"'[^']*'", "[VALUE]", q)                              # any other quoted value
    q = re.sub(r"\{[A-Za-z0-9_]+\}", "[COL]", q)
    q = re.sub(r"\b[a-z0-9]+(?:_[a-z0-9]+)+\b", "[COL]", q)           # column / table names
    q = re.sub(FOODS, "[FOOD]", q, flags=re.I)
    q = re.sub(r"\b(?:sub)?category\b", "[LEVEL]", q, flags=re.I)
    q = re.sub(ACTIVITIES, "[ACTIVITY]", q, flags=re.I)
    q = re.sub(r"(?<![\w\[])\d+(?:\.\d+)?(?![\w\]])", "[NUM]", q)
    q = re.sub(r"\[COL\] in \[COL\]", "[MEASURE]", q)                 # "column in table" -> one slot
    q = re.sub(r"\s*\((?:\[COL\]|\[MEASURE\])[^)]*\)", "", q)         # drop redundant glosses
    return re.sub(r"\s+", " ", q).strip().lower()


def tid(text):
    return "T" + hashlib.md5(text.encode()).hexdigest()[:8]


def build_set(name, labels):
    df = pd.read_csv(HERE / "data" / f"{name.lower()}.csv")
    df["sheet_row"] = df.index + 2                                    # row in the raw file (header = 1)
    df["question"] = df.Query.str.split("\n").str[0]
    df["output_requirement"] = df.Query.str.split("\n").str[1:].str.join(" ")
    df["template"] = df.Query.map(normalize)
    df["tid"] = df.template.map(tid)

    tab = df.groupby(["tid", "template"]).size().reset_index(name="count")
    tab["example_questions"] = tab.tid.map(
        df.groupby("tid").question.apply(lambda s: " || ".join(s.drop_duplicates().head(3))))

    # ---- 2. join labels
    lab = labels[labels.set == name]
    missing = set(tab.tid) - set(lab.tid)
    unused = set(lab.tid) - set(tab.tid)
    assert not missing and not unused, (name, "unlabeled:", missing, "unknown tids:", unused)
    tab = tab.merge(lab[["tid", "template_no", "parts", "reason"]], on="tid")

    # ---- 3. derive counts and label from parts
    tab["var_parts"] = tab.parts.str.count("variation")
    tab["comp_parts"] = tab.parts.str.count("comparison")
    tab["label"] = [("mixed" if v and c else "comparison" if c else "variation")
                    for v, c in zip(tab.var_parts, tab.comp_parts)]
    tab = tab.sort_values("template_no")[["template_no", "tid", "count", "template", "label",
                                          "example_questions", "parts", "var_parts", "comp_parts", "reason"]]

    rows = df.merge(tab[["tid", "template_no", "label", "var_parts", "comp_parts"]], on="tid")
    rows = rows.sort_values(["template_no", "sheet_row"])[
        ["sheet_row", "template_no", "tid", "label", "question", "var_parts", "comp_parts",
         "template", "output_requirement", "Answer"]]
    assert len(rows) == len(df) == tab["count"].sum()
    return tab, rows


# ---------------------------------------------------------------- 4. workbook
PROMPT = """Label each question template as comparison, variation or mixed.
Read the template together with its example_questions (the template alone can hide food, activity or column words).
Split the question into parts (each separate ask: ", and did...", ", and what...", "while", "along with"). Several measures inside one ask ("did X and Y both increase") are ONE part.
Label each part, then the whole template:
- all parts comparison -> comparison
- all parts variation -> variation
- at least one comparison part and one variation part -> mixed

COMPARISON part = compares specific data points against ONE reference point (not a long trend):
 a) Magnitude: "how much higher / how many more / how many minutes longer ... compared to the previous day", and "how many more X on the most active day compared to the least active day".
 b) Pairwise: "which is higher / greater / longer / more often: A or B", and cross-measure "how many more X than Y" (even when units differ).
 c) Direction vs a single point: "did X increase / decrease / was it higher / lower / stay the same compared to the previous day (or yesterday)", including an implied previous day.
 d) Week vs previous week: "did the user's [measure] within a week increase or decrease or remain the same, compared to the previous week?"
 e) Equality vs the previous day: "did the user eat the same category on [date] as on the previous day?"

VARIATION part = everything else:
 - value lookups, aggregates, counts: "what was X on [date]", total, average, minimum, maximum, "on how many days did X exceed a threshold".
 - extremum plus lookup: "on the day with the highest/lowest X, what was Y", "which day had the highest X". Finding a max/min/mode is variation even when worded "how many more".
 - most common / most frequent category, subcategory or cooking_style.
 - "above the average?" questions, and "largest gap between the maximum of X and the minimum of Y".
 - long trends: "how many consecutive days/weeks did X increase/decrease".
 - half-week shifts: first half vs second half of the week.
 - conditions over several days: "for days with increasing X and increasing Y compared to the previous day, do at least half of those days also have...".

Every template also gets parts (e.g. "comparison + variation") and a short reason."""

README = [
    ("What this is", "Every LifeAgentBench question (sets NC, TA, FQ, AS, CQ) is grouped into a template and "
                     "labeled comparison, variation or mixed. Built by build_workbook.py from data/*.csv and labels.csv."),
    ("1. Templates", "Details that change between questions (user, date, measure, food, activity, numbers) are replaced "
                     "with slots. Questions with the same normalized text share a template. tid = 'T' + first 8 "
                     "characters of the MD5 of that text, so the same text always gets the same tid."),
    ("2. Labels", "Each template was read with its example questions and split into parts (separate asks). Each part is "
                  "comparison or variation (rules on sheet Labeling_prompt). The labels are stored in labels.csv."),
    ("3. Template label", "All parts comparison -> comparison. All parts variation -> variation. Both -> mixed."),
    ("4. Part counts", "var_parts / comp_parts = number of variation / comparison parts in one question. "
                       "Variation parts of a set = sum of var_parts over its questions (same for comparison)."),
    ("<SET>_templates", "One row per template: template_no, tid, count (questions), template (normalized text), label, "
                        "example_questions (up to 3, split by ||), parts, var_parts, comp_parts, reason."),
    ("<SET>_rows", "One row per question: sheet_row (row in data/<set>.csv, header = 1), template_no, tid, label, "
                   "question, var_parts, comp_parts, template, output_requirement, Answer."),
]

BLUE, LIGHT = PatternFill("solid", fgColor="1F4E78"), PatternFill("solid", fgColor="DDEBF7")
BOX = Border(*(Side(style="thin", color="BFBFBF"),) * 4)
WIDTHS = {"template": 70, "question": 90, "example_questions": 90, "output_requirement": 40,
          "Answer": 30, "reason": 50, "parts": 24}


def write_readme(ws, stats):
    ws.sheet_view.showGridLines = False
    for col, w in zip("ABCDEFGHI", (24, 14, 12, 13, 13, 12, 14, 14, 13)):
        ws.column_dimensions[col].width = w
    ws["A1"] = "README - LifeAgentBench question labeling"
    ws["A1"].font = Font(bold=True, size=16)
    r = 3
    for head, text in README:
        ws.cell(r, 1, head).font = Font(bold=True)
        ws.cell(r, 2, text).alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=9)
        ws.row_dimensions[r].height = 15 * (1 + len(text) // 110)
        r += 1
    r += 1
    for c in range(1, 10):
        ws.cell(r, c).fill = BLUE
    ws.cell(r, 1, "Statistics").font = Font(bold=True, size=12, color="FFFFFF")
    r += 1
    for j, h in enumerate(stats.columns, 1):
        cell = ws.cell(r, j, h)
        cell.font, cell.fill, cell.border = Font(bold=True), LIGHT, BOX
        cell.alignment = Alignment(wrap_text=True)
    for rec in stats.itertuples(index=False):
        r += 1
        for j, v in enumerate(rec, 1):
            cell = ws.cell(r, j, v)
            cell.border = BOX
            if rec[0] == "Total":
                cell.font = Font(bold=True)


def main():
    labels = pd.read_csv(LABELS_CSV)
    sheets, stats = {}, []
    for s in SETS:
        tab, rows = build_set(s, labels)
        sheets[f"{s}_templates"], sheets[f"{s}_rows"] = tab, rows
        q = rows.label.value_counts()
        stats.append({"Set": s, "Questions": len(rows), "Templates": len(tab),
                      "comparison": q.get("comparison", 0), "variation": q.get("variation", 0),
                      "mixed": q.get("mixed", 0), "Variation parts": rows.var_parts.sum(),
                      "Comparison parts": rows.comp_parts.sum(),
                      "Total parts": rows.var_parts.sum() + rows.comp_parts.sum()})
    stats = pd.DataFrame(stats)
    stats.loc[len(stats)] = ["Total"] + stats.iloc[:, 1:].sum().tolist()
    stats.iloc[:, 1:] = stats.iloc[:, 1:].astype(int)

    OUT.parent.mkdir(exist_ok=True)
    with pd.ExcelWriter(OUT, engine="openpyxl") as w:
        pd.DataFrame().to_excel(w, sheet_name="README")
        pd.DataFrame({"Labeling prompt": PROMPT.split("\n")}).to_excel(w, sheet_name="Labeling_prompt", index=False)
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name, index=False)
        book = w.book
        write_readme(book["README"], stats)
        book["Labeling_prompt"].column_dimensions["A"].width = 140
        for name in sheets:
            ws = book[name]
            ws.freeze_panes = "A2"
            for i, c in enumerate(ws[1], 1):
                ws.column_dimensions[get_column_letter(i)].width = WIDTHS.get(c.value, 14)

    print(stats.to_string(index=False))
    print("\nSaved", OUT.relative_to(HERE))


if __name__ == "__main__":
    main()
