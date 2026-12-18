import os
import sys
from pathlib import Path


QUERY = """
SELECT studentno, COUNT(*) AS result_count
FROM results
WHERE course = ?
GROUP BY studentno
HAVING COUNT(*) > ?
ORDER BY studentno
"""


def main() -> int:
    try:
        import pyodbc
    except ModuleNotFoundError as error:
        if error.name != "pyodbc":
            raise
        print(
            "Missing dependency 'pyodbc'. Install it with: python -m pip install pyodbc",
            file=sys.stderr,
        )
        return 1

    try:
        import matplotlib.pyplot as plt
    except ModuleNotFoundError as error:
        if error.name != "matplotlib":
            raise
        print(
            "Missing dependency 'matplotlib'. Install it with: "
            "python -m pip install matplotlib",
            file=sys.stderr,
        )
        return 1

    driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "StudentResults")
    connection_string = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
    )

    try:
        with pyodbc.connect(connection_string) as connection:
            rows = connection.cursor().execute(QUERY, "DBS21", 2).fetchall()
    except pyodbc.Error as error:
        print(f"Database query failed: {error}", file=sys.stderr)
        return 1

    student_numbers = [row[0] for row in rows]
    result_counts = [row[1] for row in rows]
    student_count = len(rows)
    print(f"Students with more than 2 results for DBS21: {student_count}")

    figure, axis = plt.subplots(figsize=(8, 5))
    if student_numbers:
        bars = axis.bar(
            [str(student_number) for student_number in student_numbers],
            result_counts,
            color="steelblue",
        )
        axis.bar_label(bars, padding=3)
        axis.set_ylim(0, max(result_counts) + 1)
    else:
        axis.text(
            0.5,
            0.5,
            "No students met the criteria",
            ha="center",
            va="center",
            transform=axis.transAxes,
        )

    axis.set_title(f"DBS21 students with more than 2 results (total: {student_count})")
    axis.set_xlabel("Student number")
    axis.set_ylabel("Number of results")
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()

    chart_path = Path(__file__).with_name("DBS21_student_results.png")
    figure.savefig(chart_path, dpi=150)
    print(f"Chart saved to: {chart_path}")
    plt.show()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
