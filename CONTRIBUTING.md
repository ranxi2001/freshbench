# 贡献指南

感谢你帮助改进 FreshBench。这个项目依赖准确的来源标注、清晰的时间戳和谨慎的数据核验。

## 基本原则

- 只提交公开发布后的题目和解答。
- 每道题和每条解答都必须包含可核验的公开来源 URL 或引用信息。
- 不提交猜测、重构、泄露或未公开的考试内容。
- 保持题目原意不变；如需规范排版，应确保数学符号和条件不产生歧义。
- 公式优先使用结构化 LaTeX。
- 未核验的解答必须标记为 `"verified": false`。
- 未完成公开来源核验的数据应保留 `verification_status: needs_public_source_verification`。

## 数据提交检查清单

提交前请确认：

- `problems.jsonl` 和 `solutions.jsonl` 是合法 JSONL。
- 每道题都有稳定的 `id`。
- 每条解答的 `problem_id` 都指向已存在的题目。
- `source.name`、`source.url` 和可用的发布时间或采集时间已经填写。
- 运行以下命令可以通过：

```bash
python scripts/validate_dataset.py data/gaokao_math_2026
```

## Pull Request 范围

请保持 PR 聚焦。推荐一次 PR 只新增或修正一组相关题目、来源元数据、解答校对或校验逻辑。

## 版权和移除请求

如果你发现仓库中包含不应再分发的材料，请提交 issue，并提供受影响的条目 ID、来源和原因。维护者应及时移除或替换相关内容，并尽量保留必要的审计记录。
