# Student Data Application

A small Python program that helps college staff to see how students are performing. It reads marks from a CSV file, checks them, and shows each student's average and result with a class summary.

## Requirements

- Python 3.10 or newer
- The packages in `requirements.txt`

## Setup

1. Download or clone this repository and open a terminal in its folder.
2. Install the packages:

       python -m pip install -r requirements.txt

## How to use it

    python student_app.py data/students.csv

To use a different pass mark (the default is 50):

    python student_app.py data/students.csv --pass-mark 60

## Your CSV file

The file needs these columns: `StudentID`, `Name`, `Programme`, `Maths`, `Programming`, `Statistics`. Marks must be from 0 to 100.

| Result | Meaning |
|---|---|
| Pass | The average is equal to or above the pass mark |
| Fail | The average is below the pass mark |
| Incomplete | A mark is missing or is not a number from 0 to 100 |

## If something goes wrong

| Message | What to do |
|---|---|
| The file was not found | Check the file name and folder |
| Missing columns | Add the columns named in the message |
| Different records for the same ID | Correct that student in the file |
| The pass mark must be from 0 to 100 | Enter a pass mark in that range |

## Run the tests

    python -m pytest

GitHub Actions also runs the tests automatically after every push.

The students in `data/students.csv` are invented.
