import pandas as pd
import json, ast, re

def parse_messages(raw):
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return None
    s = str(raw).strip()

    # remove wrapping quotes (common after CSV export)
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        s = s[1:-1]
    s = s.replace('\\"', '"')

    # try JSON then Python literal
    for fn in (json.loads, ast.literal_eval):
        try:
            obj = fn(s)
            if isinstance(obj, list):
                return obj
        except Exception:
            pass

    # salvage: extract { ... } chunks and parse each dict
    chunks = re.findall(r"\{.*?\}", s, flags=re.S)
    msgs = []
    for ch in chunks:
        try:
            d = ast.literal_eval(ch)
            if isinstance(d, dict) and "role" in d and "content" in d:
                msgs.append({"role": d["role"], "content": d["content"]})
        except Exception:
            continue
    return msgs if msgs else None

def format_messages(msgs):
    if not isinstance(msgs, list):
        return ""
    out = []
    for m in msgs:
        role = str(m.get("role","unknown")).upper().strip()
        content = str(m.get("content","")).strip()
        out.append(f"[{role}] {content}")
    return "\n\n".join(out)

# JSONL load (best)
df = pd.read_json("healthbench.jsonl", lines=True)

# if your column name differs, change "prompt"
df["parsed"] = df["prompt"].apply(parse_messages)
df["readable"] = df["parsed"].apply(format_messages)

# save good rows + failures for inspection
df[df["parsed"].isna()][["prompt"]].to_csv("parse_failures.csv", index=False)
df.to_parquet("cleaned_dataset.parquet", index=False)
df[["prompt_id", "readable"]].to_csv("cleaned_conversations.csv", index=False)