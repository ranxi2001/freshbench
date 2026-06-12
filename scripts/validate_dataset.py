"""Validate FreshBench JSONL dataset files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable

try:
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover - depends on local environment
    Draft202012Validator = None


ROOT = Path(__file__).resolve().parents[1]
PROBLEM_SCHEMA = ROOT / "schemas" / "problem.schema.json"
SOLUTION_SCHEMA = ROOT / "schemas" / "solution.schema.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def iter_jsonl(path: Path) -> Iterable[tuple[int, dict[str, Any]]]:
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                value = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: each JSONL row must be an object")
            yield line_number, value


def validate_rows(path: Path, schema_path: Path) -> list[dict[str, Any]]:
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema) if Draft202012Validator else None
    rows: list[dict[str, Any]] = []
    for line_number, row in iter_jsonl(path):
        if validator:
            errors = sorted(validator.iter_errors(row), key=lambda err: list(err.path))
            if errors:
                details = "; ".join(
                    f"{'.'.join(map(str, error.path)) or '<root>'}: {error.message}"
                    for error in errors
                )
                raise ValueError(f"{path}:{line_number}: schema validation failed: {details}")
        else:
            validate_required_fields(path, line_number, row, schema)
        rows.append(row)
    return rows


def validate_required_fields(
    path: Path,
    line_number: int,
    row: dict[str, Any],
    schema: dict[str, Any],
) -> None:
    missing = [field for field in schema.get("required", []) if field not in row]
    if missing:
        raise ValueError(f"{path}:{line_number}: missing required fields: {', '.join(missing)}")


def validate_dataset(dataset_dir: Path) -> None:
    problems_path = dataset_dir / "problems.jsonl"
    solutions_path = dataset_dir / "solutions.jsonl"
    metadata_path = dataset_dir / "metadata.json"

    for path in [metadata_path, problems_path, solutions_path]:
        if not path.exists():
            raise FileNotFoundError(f"Missing required file: {path}")

    load_json(metadata_path)
    problems = validate_rows(problems_path, PROBLEM_SCHEMA)
    solutions = validate_rows(solutions_path, SOLUTION_SCHEMA)

    problem_ids = {row["id"] for row in problems}
    duplicate_problem_ids = find_duplicates(row["id"] for row in problems)
    duplicate_solution_ids = find_duplicates(row["id"] for row in solutions)
    if duplicate_problem_ids:
        raise ValueError(f"Duplicate problem ids: {', '.join(sorted(duplicate_problem_ids))}")
    if duplicate_solution_ids:
        raise ValueError(f"Duplicate solution ids: {', '.join(sorted(duplicate_solution_ids))}")

    missing = sorted({row["problem_id"] for row in solutions} - problem_ids)
    if missing:
        raise ValueError(f"Solutions reference missing problem ids: {', '.join(missing)}")

    if Draft202012Validator is None:
        print("jsonschema is not installed; performed required-field validation only")
    print(
        f"Validated {dataset_dir}: "
        f"{len(problems)} problems, {len(solutions)} solutions"
    )


def find_duplicates(values: Iterable[str]) -> set[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return duplicates


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset_dir",
        type=Path,
        help="Path to a dataset directory containing metadata.json, problems.jsonl, and solutions.jsonl.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        validate_dataset(args.dataset_dir)
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
