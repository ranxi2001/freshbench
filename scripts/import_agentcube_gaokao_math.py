"""Import the local AgentCube Gaokao math draft into FreshBench JSONL.

The source files are treated as an unverified transcription draft. The importer
keeps that status explicit in every generated record.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DATASET = "FreshBench-GaokaoMath-2026"
PAPER_TYPE = "National Unified"
PROVINCE = "National"
COLLECTED_AT = "2026-06-12T10:07:54+08:00"

QUESTION_TYPES = {
    **{number: "single_choice" for number in range(1, 9)},
    **{number: "multiple_choice" for number in range(9, 12)},
    **{number: "fill_blank" for number in range(12, 15)},
    15: "short_answer",
    16: "calculation",
    17: "proof",
    18: "calculation",
    19: "proof",
}

POINTS = {
    **{number: 5 for number in range(1, 9)},
    **{number: 6 for number in range(9, 12)},
    **{number: 5 for number in range(12, 15)},
    15: 13,
    16: 15,
    17: 15,
    18: 17,
    19: 17,
}

SECTIONS = {
    **{number: "single_choice" for number in range(1, 9)},
    **{number: "multiple_choice" for number in range(9, 12)},
    **{number: "fill_blank" for number in range(12, 15)},
    **{number: "free_response" for number in range(15, 20)},
}

ANSWER_OVERRIDES: dict[int, Any] = {
    1: "B",
    2: "A",
    3: "C",
    4: "D",
    5: "D",
    6: "B",
    7: "B",
    8: "A",
    9: "ACD",
    10: "BC",
    11: "BCD",
    12: None,
    13: "$\\dfrac{3\\pi}{2}$; $1$",
    14: "$\\sqrt[3]{\\frac32}$",
    15: "Part 2 distance: $1$",
    16: "$\\cos A=\\frac13$; $CE=3\\sqrt5$",
    17: "See solution record.",
    18: "Part 1: $\\frac{x^2}{4}+\\frac{y^2}{3}=1$; Part 2 needs verification.",
    19: "See solution record.",
}

ANSWER_STATUS = {
    12: "unknown_in_source",
    18: "partial_needs_verification",
}


def parse_question_blocks(markdown: str) -> dict[int, str]:
    matches = list(re.finditer(r"^###\s+(\d+)\.", markdown, flags=re.MULTILINE))
    blocks: dict[int, str] = {}
    for index, match in enumerate(matches):
        number = int(match.group(1))
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        blocks[number] = markdown[start:end].strip()
    return blocks


def strip_answer_sections(block: str) -> str:
    block = strip_trailing_section_heading(block)
    answer_match = re.search(r"^\*\*答案", block, flags=re.MULTILINE)
    if not answer_match:
        return block.strip()
    return block[: answer_match.start()].strip()


def strip_trailing_section_heading(block: str) -> str:
    return re.split(r"^\s*##\s+", block, maxsplit=1, flags=re.MULTILINE)[0].strip()


def extract_options(block: str) -> tuple[str, list[str]]:
    options: list[str] = []
    question_lines: list[str] = []
    option_pattern = re.compile(r"^([A-D])\.\s+(.+?)\s*$")
    for line in block.splitlines():
        match = option_pattern.match(line.strip())
        if match:
            options.append(f"{match.group(1)}. {match.group(2).rstrip()}")
        else:
            question_lines.append(line.rstrip())
    return "\n".join(question_lines).strip(), options


def extract_solution(block: str) -> str:
    block = strip_trailing_section_heading(block)
    answer_match = re.search(r"^\*\*答案", block, flags=re.MULTILINE)
    if not answer_match:
        return ""
    return normalize_solution_text(block[answer_match.start() :].strip())


def normalize_solution_text(text: str) -> str:
    text = re.sub(r"\n-{3,}\s*$", "", text.strip())
    text = re.sub(
        r"见原图 `answer-[^`]+`(?:[、，,]\s*`answer-[^`]+`)*(?: 与 `answer-[^`]+`)?",
        "本地答案截图中包含更完整解析，开源前需转写并核验",
        text,
    )
    text = re.sub(
        r"本地答案截图中包含更完整解析，开源前需转写并核验[、，,]\s*`answer-[^`]+`",
        "本地答案截图中包含更完整解析，开源前需转写并核验",
        text,
    )
    return text.strip()


def source_metadata(source_dir: Path, source_file: str) -> dict[str, Any]:
    return {
        "name": "AgentCube local benchmark-data transcription draft",
        "url": f"local:agentcube/benchmark-data/{source_file}",
        "local_path_note": "Original local source directory was provided by the dataset maintainer and is not a public URL.",
        "retrieved_at": COLLECTED_AT,
        "verification_status": "needs_public_source_verification",
    }


def problem_id(number: int) -> str:
    return f"fb-gm2026-national-unified-{number:03d}"


def build_problem(number: int, question_block: str, source_dir: Path) -> dict[str, Any]:
    question_text, options = extract_options(question_block)
    question_text = question_text.replace(
        "./2026-gaokao-math-q15-figure.png",
        "./assets/2026-gaokao-math-q15-figure.png",
    )
    record: dict[str, Any] = {
        "id": problem_id(number),
        "dataset": DATASET,
        "exam": "Gaokao",
        "year": 2026,
        "subject": "Mathematics",
        "province": PROVINCE,
        "paper_type": PAPER_TYPE,
        "question_number": number,
        "question_type": QUESTION_TYPES[number],
        "section": SECTIONS[number],
        "points": POINTS[number],
        "question": question_text,
        "answer": ANSWER_OVERRIDES[number],
        "answer_status": ANSWER_STATUS.get(number, "draft_needs_verification"),
        "grading_type": "exact_match" if number <= 14 else "manual_or_judge",
        "source": source_metadata(source_dir, "2026-gaokao-math-questions.md"),
        "collected_at": COLLECTED_AT,
        "verification_status": "needs_public_source_verification",
        "tags": ["gaokao", "math", "2026", "fresh", "draft"],
    }
    if options:
        record["options"] = options
    if number == 15:
        record["assets"] = [
            {
                "path": "assets/2026-gaokao-math-q15-figure.png",
                "type": "image",
                "description": "Figure for problem 15 from local transcription draft.",
                "license_status": "needs_verification",
            }
        ]
    return record


def build_solution(number: int, full_block: str, source_dir: Path) -> dict[str, Any]:
    return {
        "id": f"{problem_id(number)}-sol-001",
        "problem_id": problem_id(number),
        "dataset": DATASET,
        "answer": ANSWER_OVERRIDES[number],
        "answer_status": ANSWER_STATUS.get(number, "draft_needs_verification"),
        "solution": extract_solution(full_block),
        "source": source_metadata(source_dir, "2026-gaokao-math.md"),
        "verified": False,
        "verification_status": "needs_public_source_verification",
        "created_at": COLLECTED_AT,
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True))
            handle.write("\n")


def update_metadata(path: Path, problem_count: int, solution_count: int) -> None:
    metadata = json.loads(path.read_text(encoding="utf-8"))
    metadata.update(
        {
            "status": "draft_unverified",
            "updated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "num_problems": problem_count,
            "num_solutions": solution_count,
            "source_files": [
                "local:agentcube/benchmark-data/2026-gaokao-math-questions.md",
                "local:agentcube/benchmark-data/2026-gaokao-math.md",
            ],
            "verification_status": "needs_public_source_verification",
        }
    )
    path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def import_dataset(source_dir: Path, dataset_dir: Path) -> None:
    questions_path = source_dir / "2026-gaokao-math-questions.md"
    full_path = source_dir / "2026-gaokao-math.md"
    if not questions_path.exists():
        raise FileNotFoundError(f"Missing source file: {questions_path}")
    if not full_path.exists():
        raise FileNotFoundError(f"Missing source file: {full_path}")

    question_blocks = parse_question_blocks(questions_path.read_text(encoding="utf-8"))
    full_blocks = parse_question_blocks(full_path.read_text(encoding="utf-8"))

    expected = set(range(1, 20))
    if set(question_blocks) != expected:
        raise ValueError(f"Question file should contain problems 1-19, got {sorted(question_blocks)}")
    if set(full_blocks) != expected:
        raise ValueError(f"Solution file should contain problems 1-19, got {sorted(full_blocks)}")

    problems = [
        build_problem(number, strip_answer_sections(question_blocks[number]), source_dir)
        for number in range(1, 20)
    ]
    solutions = [build_solution(number, full_blocks[number], source_dir) for number in range(1, 20)]

    dataset_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(dataset_dir / "problems.jsonl", problems)
    write_jsonl(dataset_dir / "solutions.jsonl", solutions)
    update_metadata(dataset_dir / "metadata.json", len(problems), len(solutions))

    assets_dir = dataset_dir / "assets"
    assets_dir.mkdir(exist_ok=True)
    figure_source = source_dir / "2026-gaokao-math-q15-figure.png"
    if figure_source.exists():
        shutil.copy2(figure_source, assets_dir / figure_source.name)

    print(f"Imported {len(problems)} problems and {len(solutions)} solutions into {dataset_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=Path("..") / "agentcube" / "benchmark-data",
        help="Directory containing AgentCube benchmark markdown and image files.",
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("data") / "gaokao_math_2026",
        help="FreshBench dataset directory to write.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    import_dataset(args.source_dir.resolve(), args.dataset_dir.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
