"""
Prove every exercise is solvable and every check actually checks:
  1. the reference solution PASSES its check_code
  2. the untouched starter_code FAILS (no exercise passes by doing nothing)

Run:  python tests/test_exercises.py [--skip-heavy]

Importing this module must not run the harness. pytest collects tests/ and
would otherwise exit during collection.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
sys.path.insert(0, str(Path(__file__).parent))

from curriculum import PROJECTS  # noqa: E402
from runner import run_exercise  # noqa: E402
from reference_solutions import SOLUTIONS  # noqa: E402


def main() -> int:
    skip_heavy = "--skip-heavy" in sys.argv
    failures: list[str] = []
    _run_harness(skip_heavy, failures)
    print()
    if failures:
        print(f"{len(failures)} problem(s):")
        for item in failures:
            print("-", item)
        return 1
    print("ALL EXERCISES OK: solutions pass, starters fail.")
    return 0


def _run_harness(skip_heavy: bool, failures: list[str]) -> None:
    for project in PROJECTS:
        for exercise in project["exercises"]:
            heavy = exercise.get("heavy", False)
            if heavy and skip_heavy:
                print(f"SKIP   {exercise['id']} (heavy)")
                continue

            solution = SOLUTIONS.get(exercise["id"])
            if solution is None:
                failures.append(f"{exercise['id']}: no reference solution")
                continue

            result = run_exercise(solution, exercise["check_code"], heavy=heavy)
            if not result["passed"]:
                failures.append(
                    f"{exercise['id']}: SOLUTION FAILED\n{result['error']}\n{result['output']}"
                )
                print(f"FAIL   {exercise['id']} (solution rejected)")
            else:
                tail = result["output"].strip().splitlines()[-1][:70]
                print(f"pass   {exercise['id']}: {tail}")

            starter = run_exercise(exercise["starter_code"], exercise["check_code"], heavy=heavy)
            if starter["passed"]:
                failures.append(f"{exercise['id']}: STARTER CODE PASSES (check is too weak)")
                print(f"WEAK   {exercise['id']} (starter passes!)")


if __name__ == "__main__":
    sys.exit(main())
