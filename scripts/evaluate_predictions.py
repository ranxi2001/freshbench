"""Evaluate answer predictions against FreshBench problem answers."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable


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


def normalize_answer(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return " ".join(value.strip().split()).lower()
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def load_answer_key(problems_path: Path) -> dict[str, Any]:
    answer_key: dict[str, Any] = {}
    for line_number, row in iter_jsonl(problems_path):
        if "id" not in row:
            raise ValueError(f"{problems_path}:{line_number}: missing id")
        if "answer" not in row or row["answer"] is None:
            continue
        answer_key[row["id"]] = row["answer"]
    return answer_key


def evaluate(problems_path: Path, predictions_path: Path) -> dict[str, Any]:
    answer_key = load_answer_key(problems_path)
    total = 0
    correct = 0
    missing_gold = 0
    seen_predictions: set[str] = set()

    for line_number, row in iter_jsonl(predictions_path):
        if "id" not in row:
            raise ValueError(f"{predictions_path}:{line_number}: missing id")
        if "answer" not in row:
            raise ValueError(f"{predictions_path}:{line_number}: missing answer")

        problem_id = row["id"]
        if problem_id in seen_predictions:
            raise ValueError(f"{predictions_path}:{line_number}: duplicate prediction id {problem_id}")
        seen_predictions.add(problem_id)

        if problem_id not in answer_key:
            missing_gold += 1
            continue

        total += 1
        if normalize_answer(row["answer"]) == normalize_answer(answer_key[problem_id]):
            correct += 1

    accuracy = correct / total if total else 0.0
    return {
        "evaluated": total,
        "correct": correct,
        "accuracy": accuracy,
        "missing_gold": missing_gold,
        "gold_with_answers": len(answer_key),
        "predictions": len(seen_predictions),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problems", type=Path, required=True, help="Path to problems.jsonl.")
    parser.add_argument("--predictions", type=Path, required=True, help="Path to prediction JSONL.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = evaluate(args.problems, args.predictions)
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
