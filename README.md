# Snowflake AI experiment ❄️

[![CI](https://github.com/Marianandrade23/snowflake-ai-experiment/actions/workflows/ci.yml/badge.svg)](https://github.com/Marianandrade23/snowflake-ai-experiment/actions)

**This is a student project, made for learning purposes.** It is part of my Snowflake learning journey: over winter break I finished *Introduction to Snowflake* and *Introduction to Data Modeling in Snowflake*, and I wanted to test what I learned.

## The idea

I ask an AI the same business question two times:

1. **With only the raw tables.** The AI sees the tables and has to guess what words like "revenue" mean.
2. **With clear definitions.** The AI also gets a short list that explains "revenue", "scrap rate" and a few more words.

Then I check which answers are right.

## Why it matters

In my practice data, forgetting to leave out cancelled orders makes revenue look 7% higher:

| 2025 revenue | Amount |
|---|---|
| Correct (no cancelled orders) | $1,838,958.80 |
| Cancelled orders left in by mistake | $1,967,684.30 |

The second query runs fine. There is no error and no warning. The answer is just wrong.

## Results

**The definitions made a big difference, but they did not fix everything.**

I asked three small AI models nine business questions, three times each. That is 81 answers for each way of asking.

| | Correct | Wrong number | SQL error |
|---|---|---|---|
| Only raw tables | 1 of 81 | 46 of 81 | 34 of 81 |
| With definitions | 28 of 81 | 10 of 81 | 43 of 81 |

Correct answers for each model:

| Model | Only raw tables | With definitions |
|---|---|---|
| qwen2.5:1.5b (smallest) | 1 of 27 | 8 of 27 |
| llama3.2:3b | 0 of 27 | 2 of 27 |
| qwen2.5:7b (biggest) | 0 of 27 | 18 of 27 |

What I noticed:

- **Definitions help most when the model can already write SQL.** The biggest model went from 0 to 18 correct. It also got every control question right both ways, so basic SQL was not its problem.
- **There were fewer silent mistakes.** Wrong numbers went from 46 down to 10.
- **There were more SQL errors.** They went from 34 to 43, all because of the two smaller models. 25 of the 86 errors (both ways together) came from treating a date like text (`order_date LIKE '2025%'`), which DuckDB does not allow.
- **Definitions are not magic.** Even with the rule in front of it, the biggest model once left the cancelled orders in and answered $1,967,684.30, exactly the mistake from the table above.
- **Two questions were never answered correctly:** revenue by region and on-time delivery rate.

You can see the [full tables](results/summary.md) and [every query the AI wrote](results/results.csv).

## Try it yourself

You don't need a Snowflake account or an API key. It is free and runs on your own computer. You need [Python](https://www.python.org/) and [Ollama](https://ollama.com), a free app that runs AI models locally.

```bash
git clone https://github.com/Marianandrade23/snowflake-ai-experiment.git
cd snowflake-ai-experiment
pip install -r requirements.txt
ollama pull qwen2.5:7b

python ask_twice.py
```

You will see both queries, both answers and the correct answer. To try another question:

```bash
python ask_twice.py --question scrap_rate
```

The full experiment uses three models and is slow on a laptop:

```bash
ollama pull qwen2.5:1.5b
ollama pull llama3.2:3b
python ask_twice.py --all
```

## How it works

1. `make_data.py` makes a small, invented factory that sells bike parts.
2. `ask_twice.py` asks an AI model to write SQL, once without and once with [the definitions](definitions.md).
3. The SQL runs on the data with [DuckDB](https://duckdb.org), a free database that works on a laptop.
4. `grade.py` compares the answer with the answer key in `questions.py`.

There are 12 questions. Nine use business words. The other three are **control questions**, like "How many customers are in the West region?". They need no definitions, so their scores should not change much.

Each answer is one of these:

- **Correct**
- **Wrong number**: the query runs but the answer is wrong. This is the dangerous one, because nobody notices.
- **SQL error**: the query doesn't run. Annoying, but at least you know.

## What I learned about Snowflake

The [`snowflake`](snowflake) folder has small scripts for the things that surprised me:

| Script | What it shows |
|---|---|
| [`01_setup.sql`](snowflake/01_setup.sql) | A warehouse is the computer that runs queries, not the place where data lives. Auto-suspend turns it off. |
| [`02_primary_key_surprise.sql`](snowflake/02_primary_key_surprise.sql) | Standard tables accept the same primary key twice, so checking for duplicates is your job. |
| [`03_undrop.sql`](snowflake/03_undrop.sql) | How to bring back a dropped table with `UNDROP`. |
| [`04_definitions_as_views.sql`](snowflake/04_definitions_as_views.sql) | How to save the definitions in the database, so nobody has to remember them. |

## Good to know

- The data is made up. I chose the 7% on purpose, to have a mistake that is easy to miss.
- The AI experiment runs on DuckDB, not on Snowflake. The Snowflake scripts have not been tested on a real account yet.
- It is a small test: 12 questions and three small AI models. Bigger models could do better.
- Without definitions the AI can't know my rules, so I expected low scores there. The experiment measures how much writing them down helps.
- The definitions explain how to calculate each number. That is the point, but it is also a big hint.

## Next steps

- [x] Add the results
- [ ] Run the scripts in a Snowflake trial account
- [ ] Try the experiment inside Snowflake

If you are learning too, feel free to copy this and try your own questions!
