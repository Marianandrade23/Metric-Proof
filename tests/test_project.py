"""Check the data, the answer key and the grader. No AI needed."""

import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from ask_twice import build_prompt, extract_sql  # noqa: E402
from database import connect, run_select  # noqa: E402
from grade import is_correct  # noqa: E402
from questions import QUESTIONS  # noqa: E402

TRAPS = [q for q in QUESTIONS if "trap" in q]


@pytest.fixture(scope="module")
def con():
    return connect()


def test_cancelled_orders_make_revenue_look_about_7_percent_higher(con):
    revenue = QUESTIONS[0]
    correct = run_select(con, revenue["correct"])[0][0]
    trap = run_select(con, revenue["trap"])[0][0]
    assert 1.065 < trap / correct < 1.071


@pytest.mark.parametrize("q", QUESTIONS, ids=lambda q: q["id"])
def test_the_answer_key_passes_its_own_grader(con, q):
    rows = run_select(con, q["correct"])
    assert is_correct(rows, rows, q.get("rate", False))


@pytest.mark.parametrize("q", TRAPS, ids=lambda q: q["id"])
def test_every_trap_runs_but_is_graded_wrong(con, q):
    rows = run_select(con, q["trap"])
    assert rows
    assert not is_correct(rows, run_select(con, q["correct"]), q.get("rate", False))


def test_grader_accepts_percent_only_for_rates():
    assert is_correct([(5.0,)], [(0.05,)], rate=True)
    assert not is_correct([(5.0,)], [(0.05,)])


def test_grader_ignores_row_order_but_not_missing_groups():
    expected = [("East", 10), ("West", 20)]
    assert is_correct([("West", 20), ("East", 10)], expected)
    assert not is_correct([("West", 20)], expected)
    assert not is_correct([("West", 10), ("East", 20)], expected)


def test_grader_handles_empty_answers():
    assert not is_correct([], [(5,)])
    assert not is_correct([(None,)], [(5,)])


@pytest.mark.parametrize("sql", ["DROP TABLE orders", "SELECT 1; SELECT 2", ""])
def test_only_one_select_is_allowed(con, sql):
    with pytest.raises(ValueError):
        run_select(con, sql)


def test_sql_cannot_read_files_on_my_computer(con):
    path = (Path(__file__).parent.parent / "README.md").as_posix()
    with pytest.raises(duckdb.Error):
        run_select(con, f"SELECT * FROM read_text('{path}')")


def test_the_two_prompts_differ_only_in_the_definitions():
    raw = build_prompt("T", "Q?", "raw tables")
    helped = build_prompt("T", "Q?", "with definitions")
    start = helped.index("\nBusiness definitions")
    end = helped.index("\nQuestion:")
    assert "Scrap rate" in helped and "Scrap rate" not in raw
    assert helped[:start] + helped[end:] == raw


def test_sql_is_found_inside_a_code_block():
    assert extract_sql("Sure!\n```sql\nSELECT 1\n```") == "SELECT 1"
    assert extract_sql("SELECT 1") == "SELECT 1"
