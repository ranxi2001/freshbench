# FreshBench

FreshBench 是一个带明确时间戳的新题评测基准，用于评估 Agent 和大模型在新近发布、训练阶段难以提前接触的任务上的能力。

项目关注“发布时间明确、来源可验证、发布后整理”的任务集合，目标是帮助研究者观察模型在真实新题上的数学推理、工具使用、检索和解题表现。

## 首个数据集

**FreshBench-GaokaoMath-2026** 是 FreshBench 的首个数据集，用于整理公开发布后的 **2026 年高考数学试题**，并记录每道题的来源、发布时间或采集时间、试卷信息和核验状态。

适用场景包括：

- LLM 数学推理评测
- Agent 解题能力评测
- 时间戳基准测试
- 新题发布后的污染分析和回归评测

当前数据集状态为 `draft_unverified`。已导入的初始记录来自本地 AgentCube 转写草稿，正式发布前仍需逐题核对公开来源、题面、答案和版权状态。

## 目录结构

```text
freshbench/
  README.md
  LICENSE
  CONTRIBUTING.md
  DATASET_CARD.md
  CITATION.cff
  pyproject.toml
  data/
    gaokao_math_2026/
      README.md
      metadata.json
      problems.jsonl
      solutions.jsonl
      assets/
  schemas/
    problem.schema.json
    solution.schema.json
  scripts/
    validate_dataset.py
    evaluate_predictions.py
    import_agentcube_gaokao_math.py
  examples/
    sample_predictions.jsonl
```

## 数据来源

FreshBench-GaokaoMath-2026 的目标数据来源是公开发布后的 2026 年高考数学试题。每条记录都应包含可核验的公开来源、采集时间和必要的试卷元数据。

本项目不编造、猜测或提前整理未公开试题。贡献者只应提交来自公开、可验证、发布后的来源内容。

## 数据格式

`data/gaokao_math_2026/problems.jsonl` 每行一个题目，核心字段包括：

- `id`
- `dataset`
- `exam`
- `year`
- `subject`
- `province`
- `paper_type`
- `question_number`
- `question_type`
- `question`
- `options`
- `answer`
- `source`
- `collected_at`
- `verification_status`
- `tags`

示例：

```json
{
  "id": "fb-gm2026-national-unified-001",
  "dataset": "FreshBench-GaokaoMath-2026",
  "exam": "Gaokao",
  "year": 2026,
  "subject": "Mathematics",
  "province": "National",
  "paper_type": "National Unified",
  "question_number": 1,
  "question_type": "single_choice",
  "question": "公开发布后的题目文本。",
  "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
  "answer": "A",
  "source": {
    "name": "公开发布来源",
    "url": "https://example.com/source",
    "release_date": "2026-06-07"
  },
  "collected_at": "2026-06-12T00:00:00Z",
  "verification_status": "needs_public_source_verification",
  "tags": ["gaokao", "math", "fresh"]
}
```

`data/gaokao_math_2026/solutions.jsonl` 每行一个解答：

```json
{
  "id": "fb-gm2026-national-unified-001-sol-001",
  "problem_id": "fb-gm2026-national-unified-001",
  "dataset": "FreshBench-GaokaoMath-2026",
  "answer": "A",
  "solution": "公开发布后的逐步解答。",
  "source": {
    "name": "公开发布来源",
    "url": "https://example.com/solution"
  },
  "verified": false
}
```

预测文件使用 JSONL，每行一条预测：

```json
{"id":"fb-gm2026-national-unified-001","answer":"A","reasoning":"可选的模型推理过程。"}
```

## 快速开始

```bash
git clone https://github.com/<org>/freshbench.git
cd freshbench
python -m pip install -e .
python scripts/validate_dataset.py data/gaokao_math_2026
python scripts/evaluate_predictions.py \
  --problems data/gaokao_math_2026/problems.jsonl \
  --predictions examples/sample_predictions.jsonl
```

安装 `jsonschema` 后，`validate_dataset.py` 会执行完整 JSON Schema 校验；未安装时仍会检查 JSONL 解析、必填字段、重复 ID 和解答引用关系。

## 从 AgentCube 草稿导入

如果本地存在 `agentcube/benchmark-data`，可以重新生成当前草稿数据：

```bash
python scripts/import_agentcube_gaokao_math.py \
  --source-dir ../agentcube/benchmark-data \
  --dataset-dir data/gaokao_math_2026
```

导入后的记录会保持 `verification_status: needs_public_source_verification`，表示仍需公开来源核验。

## 引用方式

```bibtex
@misc{freshbench2026,
  title        = {FreshBench: A Time-Stamped Benchmark for Newly Released Tasks},
  author       = {FreshBench Contributors},
  year         = {2026},
  howpublished = {\url{https://github.com/<org>/freshbench}},
  note         = {FreshBench-GaokaoMath-2026}
}
```

## 许可证

代码采用 MIT License。数据集元数据、Schema 和原创标注在适用范围内采用 CC BY 4.0。原始高考试题和官方材料仍受其原权利方及来源条款约束。
