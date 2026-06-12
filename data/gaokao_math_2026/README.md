# FreshBench-GaokaoMath-2026

本目录包含 FreshBench-GaokaoMath-2026 数据集文件。

当前状态为 `draft_unverified`。初始记录来自本地 AgentCube 转写草稿，正式发布或用于严肃评测前，需要逐题核对公开来源、题面、答案和版权状态。

## 文件说明

- `metadata.json`：数据集级元数据。
- `problems.jsonl`：每行一道题目。
- `solutions.jsonl`：每行一条解答或标注。
- `assets/`：题目所需的图片等资源文件。

## 收录原则

只收录公开发布后的 2026 年高考数学题目。每条记录都必须包含来源信息、采集时间和核验状态。

本数据集不应包含编造内容。草稿记录在公开来源核验完成前，应保留 `verification_status: needs_public_source_verification`。

## 校验

在仓库根目录运行：

```bash
python scripts/validate_dataset.py data/gaokao_math_2026
```
