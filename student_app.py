"""Student data application: load, clean, assess and summarise marks."""
import argparse
import sys

import pandas as pd

INFO = ["StudentID", "Name", "Programme"]
SUBJECTS = ["Maths", "Programming", "Statistics"]
DEFAULT_PASS_MARK = 50
BAND_LIMITS = [0, 50, 60, 70, 80, 101]
BAND_NAMES = ["Below 50", "50-59", "60-69", "70-79", "80-100"]


def load_students(path):
    """Read the CSV file and check that the needed columns exist."""
    students = pd.read_csv(path)
    missing = [c for c in INFO + SUBJECTS if c not in students.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    return students


def clean_students(students):
    """Remove duplicate rows and turn invalid marks into missing values."""
    students = students.drop_duplicates().reset_index(drop=True)
    is_repeated = students["StudentID"].duplicated()
    if is_repeated.any():
        repeated_ids = students.loc[is_repeated, "StudentID"].unique()
        raise ValueError("Different records for the same ID: "
                         + ", ".join(map(str, repeated_ids)))
    for subject in SUBJECTS:
        marks = pd.to_numeric(students[subject], errors="coerce")
        students[subject] = marks.where(marks.between(0, 100))
    return students


def add_results(students, pass_mark=DEFAULT_PASS_MARK):
    """Add each student's average and Pass / Fail / Incomplete result."""
    results = students.copy()
    average = results[SUBJECTS].mean(axis=1, skipna=False)
    results["Average"] = average
    results["Result"] = "Fail"
    results.loc[average >= pass_mark, "Result"] = "Pass"
    results.loc[average.isna(), "Result"] = "Incomplete"
    return results


def summarise(results):
    """Return the main figures for the whole class."""
    counts = results["Result"].value_counts()
    summary = {"Total students": len(results)}
    for result in ["Pass", "Fail", "Incomplete"]:
        summary[result] = int(counts.get(result, 0))

    averages = results["Average"].dropna()
    if averages.empty:
        summary["Class average"] = "No data"
        summary["Highest average"] = "No data"
    else:
        summary["Class average"] = round(float(averages.mean()), 1)
        summary["Highest average"] = round(float(averages.max()), 1)
    return summary


def grade_distribution(results):
    """Count how many students are in each grade band."""
    bands = pd.cut(results["Average"], BAND_LIMITS, right=False,
                   labels=BAND_NAMES)
    return bands.value_counts(sort=False)


def valid_pass_mark(text):
    """Convert the pass mark to a number and check its range."""
    try:
        pass_mark = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "the pass mark must be a number") from None
    if not 0 <= pass_mark <= 100:
        raise argparse.ArgumentTypeError(
            "the pass mark must be from 0 to 100")
    return pass_mark


def print_report(results):
    """Display the students, the summary and the grade distribution."""
    print("STUDENT RESULTS")
    print(results.to_string(index=False, na_rep="-",
                            float_format="{:.1f}".format))
    print("\nSUMMARY")
    for name, value in summarise(results).items():
        print(f"{name:<16}: {value}")
    print("\nGRADE DISTRIBUTION")
    for band, count in grade_distribution(results).items():
        print(f"{band:<16}: {count}")


def main():
    """Read the user's options, then show the report or a clear error."""
    parser = argparse.ArgumentParser(
        description="Student performance summary")
    parser.add_argument("file", help="CSV file with student marks")
    parser.add_argument("--pass-mark", type=valid_pass_mark,
                        default=DEFAULT_PASS_MARK,
                        help="from 0 to 100 (default: %(default)s)")
    args = parser.parse_args()

    try:
        students = clean_students(load_students(args.file))
    except FileNotFoundError:
        sys.exit(f"Error: the file '{args.file}' was not found.")
    except OSError as error:
        sys.exit(f"Error: the file '{args.file}' could not be opened. "
                 f"{error.strerror}.")
    except (ValueError, pd.errors.ParserError) as error:
        sys.exit(f"Error: the file could not be used. {error}")

    print_report(add_results(students, args.pass_mark))


if __name__ == "__main__":
    main()
