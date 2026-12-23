"""Automated tests for the student data application."""
import subprocess
import sys

import pandas as pd
import pytest

from student_app import add_results, clean_students, load_students, summarise

HEADER = "StudentID,Name,Programme,Maths,Programming,Statistics\n"


def results_for(*marks):
    """Return the checked results for one student with the given marks."""
    student = {"StudentID": "S1", "Name": "Test", "Programme": "Computing",
               "Maths": marks[0], "Programming": marks[1],
               "Statistics": marks[2]}
    return add_results(clean_students(pd.DataFrame([student]))).iloc[0]


def run_app(*arguments):
    """Run the program in the same way as a user would."""
    return subprocess.run([sys.executable, "student_app.py", *arguments],
                          capture_output=True, text=True)


# Normal cases
def test_normal_average_and_result():
    student = results_for(70, 80, 90)
    assert student["Average"] == 80
    assert student["Result"] == "Pass"


def test_normal_program_run():
    run = run_app("data/students.csv")
    assert run.returncode == 0
    assert "Class average   : 64.9" in run.stdout


# Boundary cases
@pytest.mark.parametrize("marks, expected", [
    ((50, 50, 50), "Pass"),
    ((50, 50, 49.9), "Fail"),
    ((0, 0, 0), "Fail"),
    ((100, 100, 100), "Pass"),
])
def test_boundary_marks(marks, expected):
    assert results_for(*marks)["Result"] == expected


# Invalid-input cases
@pytest.mark.parametrize("bad_mark", [101, -1, "absent", None])
def test_invalid_mark_is_incomplete(bad_mark):
    assert results_for(60, bad_mark, 60)["Result"] == "Incomplete"


@pytest.mark.parametrize("path", ["missing.csv", "data"])
def test_invalid_path_gives_clear_message(path):
    run = run_app(path)
    assert run.returncode != 0
    assert "Error:" in run.stderr
    assert "Traceback" not in run.stderr


@pytest.mark.parametrize("pass_mark", ["500", "-5", "abc"])
def test_invalid_pass_mark_is_rejected(pass_mark):
    run = run_app("data/students.csv", "--pass-mark", pass_mark)
    assert run.returncode != 0


def test_same_id_with_different_marks_is_rejected(tmp_path):
    file = tmp_path / "conflict.csv"
    file.write_text(HEADER + "S1,A,Computing,40,40,40\n"
                             "S1,A,Computing,90,90,90\n")
    with pytest.raises(ValueError, match="S1"):
        clean_students(load_students(file))


def test_summary_without_complete_marks(tmp_path):
    file = tmp_path / "incomplete.csv"
    file.write_text(HEADER + "S1,A,Computing,50,absent,50\n")
    summary = summarise(add_results(clean_students(load_students(file))))
    assert summary["Class average"] == "No data"
