# 长期研究记录

## 用途

当用户要求开始、继续、记录、总结或恢复果园巡天机器人研究项目时，使用本模块保存长期项目记忆。官方 Codex 长任务建议把规格、计划、约束和进度保存在 Markdown 文件中，便于后续会话回看并保持“完成”的定义一致。

研究记录放在项目内部，默认不包含原始大数据、密钥或个人信息。对 GitHub 或其他外部系统的同步只有在用户明确要求时进行。

## 初始化

在项目根目录运行技能内脚本：

```bash
python <skill-dir>/scripts/research_log.py init \
  --project-dir <project-dir> \
  --root-name research \
  --title "<project-title>"
```

脚本创建：

```text
research/
|-- INDEX.md
|-- research.json
|-- research-log.jsonl
|-- experiments/
|-- decisions/
|-- literature/
|-- data/
`-- notes/
```

`INDEX.md` 供人阅读；`research-log.jsonl` 是结构化事件源。不要手工重排 JSONL。

## 追加记录

```bash
python <skill-dir>/scripts/research_log.py add \
  --project-dir <project-dir> \
  --type experiment \
  --title "<record-title>" \
  --summary "<what happened, result, and limitation>" \
  --status completed \
  --tag perception \
  --artifact outputs/metrics.json \
  --link https://doi.org/<verified-doi>
```

允许的类型：

- `hypothesis`：待验证假设。
- `experiment`：实验设置、运行过程和结果。
- `result`：经过评价的结果或失败结果。
- `decision`：技术或研究决策及理由。
- `literature`：已核对的文献笔记。
- `data`：数据版本、清洗或标注变化。
- `meeting`：讨论、反馈和行动项。
- `next-step`：下一步任务。
- `note`：其他可追溯记录。

允许的状态：

- `open`
- `running`
- `completed`
- `failed`
- `inconclusive`
- `superseded`
- `archived`

## 记录规则

- 每次重要实验、数据处理、方法比较、结论变化和失败案例都追加新记录。
- 不覆盖历史记录；结论改变时追加新记录，并把旧记录标记为 `superseded`。
- 摘要包含实际输入、方法、结果、限制和下一步，避免只写“已运行”或“效果良好”。
- 结果链接到实际指标、图表底表、代码版本、配置或数据清单。
- 文献记录只使用已核对的题名、作者、年份和 DOI。
- 未完成或证据不足的内容使用 `open`、`running` 或 `inconclusive`。
- 记录中区分数据观察、方法结果、文献证据、推断和未验证假设。

## 继续研究

开始新一轮分析前，先读取：

1. 项目规格与约束。
2. 当前研究计划。
3. `research/INDEX.md`。
4. 与当前问题相关的最近实验、结果和决策记录。
5. 实际结果文件和代码版本。

随后检查待办、未决假设、失败案例和已废弃结论。不要仅根据聊天历史恢复项目状态。

## 汇总与回归

运行：

```bash
python <skill-dir>/scripts/research_log.py status --project-dir <project-dir>
python <skill-dir>/scripts/research_log.py render --project-dir <project-dir>
```

`status` 汇总类型和状态计数；`render` 从 JSONL 重建 Markdown 索引。研究阶段性总结应优先读取结构化记录和真实产物，再与文献背景整合。
