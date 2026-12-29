"""Ask an AI the same business question twice: without and with definitions.

    python ask_twice.py                      one question, side by side
    python ask_twice.py --question scrap_rate
    python ask_twice.py --all                the full experiment (slow)

It uses Ollama, which runs AI models on your own computer for free.
"""

import argparse
import csv
import json
import re
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import duckdb

from database import connect, describe_tables, run_select
from grade import is_correct
from questions import QUESTIONS

HERE = Path(__file__).parent
OLLAMA = "http://localhost:11434/api/chat"
MODELS = ["qwen2.5:1.5b", "llama3.2:3b", "qwen2.5:7b"]
WAYS = ["raw tables", "with definitions"]
OUTCOMES = ["correct", "wrong number", "SQL error"]

PROMPT = """You write DuckDB SQL. Answer the question with exactly one SELECT query.
Do not round numbers. Reply with only the SQL, no explanation.

Tables:
{tables}
{definitions}
Question: {question}"""


def build_prompt(tables, question, way):
    """The two prompts are identical except for the definitions."""
    definitions = ""
    if way == "with definitions":
        text = (HERE / "definitions.md").read_text(encoding="utf-8")
        definitions = f"\nBusiness definitions (always follow them):\n{text}"
    return PROMPT.format(tables=tables, definitions=definitions, question=question)


def ask(model, prompt, seed):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"temperature": 0.3, "seed": seed, "num_ctx": 4096, "num_predict": 600},
    }
    request = urllib.request.Request(
        OLLAMA, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)["message"]["content"]


def extract_sql(reply):
    """Models often wrap SQL in a ```sql block even when asked not to."""
    block = re.search(r"```(?:\w+\n)?(.*?)```", reply, re.DOTALL)
    return (block.group(1) if block else reply).strip()


def try_question(con, tables, model, question, way, seed):
    """Ask once, run the SQL, grade it. Returns (outcome, sql, rows or error)."""
    sql = extract_sql(ask(model, build_prompt(tables, question["question"], way), seed))
    try:
        rows = run_select(con, sql)
    except (duckdb.Error, ValueError) as error:
        return "SQL error", sql, str(error).splitlines()[0]
    expected = run_select(con, question["correct"])
    good = is_correct(rows, expected, question.get("rate", False))
    return ("correct" if good else "wrong number"), sql, rows


def show(rows):
    if isinstance(rows, str):
        return rows
    return "; ".join(", ".join(str(v) for v in row) for row in rows[:8]) or "(no rows)"


def demo(model, question):
    con = connect()
    tables = describe_tables(con)
    print(f"Question: {question['question']}\nModel: {model}")
    for way in WAYS:
        outcome, sql, rows = try_question(con, tables, model, question, way, seed=1)
        print(f"\n=== {way.upper()}: {outcome} ===\n{sql}\n-> {show(rows)}")
    print(f"\nCorrect answer: {show(run_select(con, question['correct']))}")


def experiment(models, repeats):
    con = connect()
    tables = describe_tables(con)
    results = []
    for model in models:
        for question in QUESTIONS:
            for way in WAYS:
                for seed in range(1, repeats + 1):
                    outcome, sql, rows = try_question(con, tables, model, question, way, seed)
                    results.append({
                        "model": model,
                        "question": question["id"],
                        "control": question.get("control", False),
                        "way": way,
                        "seed": seed,
                        "outcome": outcome,
                        "sql": sql,
                        "answer": show(rows),
                    })
                    print(f"{model:14} {question['id']:22} {way:17} {outcome}", flush=True)
    (HERE / "results").mkdir(exist_ok=True)
    with open(HERE / "results" / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, results[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    summary = summarize(results)
    (HERE / "results" / "summary.md").write_text(summary, encoding="utf-8")
    print("\n" + summary)


def summarize(results):
    lines = []
    groups = [("Business questions", False), ("Control questions", True)]
    for title, control in groups:
        lines += [f"## {title}", "", "| Model | Asked with | " + " | ".join(OUTCOMES) + " |",
                  "|---|---|---|---|---|"]
        for model in dict.fromkeys(r["model"] for r in results):
            for way in WAYS:
                counts = Counter(r["outcome"] for r in results if r["model"] == model
                                 and r["way"] == way and r["control"] == control)
                total = sum(counts.values())
                cells = " | ".join(f"{counts[o]}/{total}" for o in OUTCOMES)
                lines.append(f"| {model} | {way} | {cells} |")
        lines.append("")
    lines += ["## Correct answers per question (all models together)", "",
              "| Question | Raw tables | With definitions |", "|---|---|---|"]
    for question in dict.fromkeys(r["question"] for r in results):
        cells = []
        for way in WAYS:
            picked = [r for r in results if r["question"] == question and r["way"] == way]
            cells.append(f"{sum(r['outcome'] == 'correct' for r in picked)}/{len(picked)}")
        lines.append(f"| {question} | {cells[0]} | {cells[1]} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Ask an AI the same question twice.")
    by_id = {q["id"]: q for q in QUESTIONS}
    parser.add_argument("--question", choices=by_id, default="revenue")
    parser.add_argument("--model", help="an Ollama model, for example qwen2.5:7b")
    parser.add_argument("--all", action="store_true", help="run the full experiment")
    parser.add_argument("--repeats", type=int, default=3, help="tries per question, with --all")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    try:
        if args.all:
            experiment([args.model] if args.model else MODELS, args.repeats)
        else:
            demo(args.model or "qwen2.5:7b", by_id[args.question])
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama said no: {error.read().decode()}\nTry: ollama pull <model>")
    except urllib.error.URLError:
        raise SystemExit("I can't reach Ollama. Install it from https://ollama.com and start it.")


if __name__ == "__main__":
    main()
