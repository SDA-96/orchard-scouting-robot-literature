# 文献库的本地保存与同步

## 保存位置

个人本地主库固定为：

```text
C:\Users\116机房教师端\Documents\Codex\orchard-scouting-robot-literature
```

GitHub 仓库是镜像：

```text
https://github.com/SDA-96/orchard-scouting-robot-literature
```

本地主库中的核心文件：

- `data/literature.csv`：结构化文献索引。
- `docs/core-reviews.md`：总体综述和平台文献。
- `docs/navigation-and-mapping.md`：导航、SLAM、LiDAR 和地图。
- `docs/perception-and-datasets.md`：检测、分割、三维感知和数据集。
- `docs/yield-and-health.md`：产量、病虫害和树体健康。
- `docs/evaluation.md`：评价、数据划分和结论审查。

## 添加文献

### 1. 核对来源

只根据实际打开的论文页、DOI 页面、出版社页面或官方数据集页填写元数据。无法确认的作者、年份、期刊、DOI 或指标留空并标记“待核对”，不得猜测。

### 2. 本地查重

优先以 DOI 为稳定标识，其次使用 URL、标准化题名和年份。同一论文的不同 DOI 版本应合并或明确标注关系。

运行：

```bash
python <skill-dir>/scripts/literature_index.py check \
  --repo "C:\Users\116机房教师端\Documents\Codex\orchard-scouting-robot-literature"
```

### 3. 写入结构化索引

```bash
python <skill-dir>/scripts/literature_index.py add \
  --repo "C:\Users\116机房教师端\Documents\Codex\orchard-scouting-robot-literature" \
  --stage Perception \
  --priority B \
  --type Review \
  --year 2026 \
  --title "<verified-title>" \
  --venue "<verified-venue>" \
  --doi "<verified-doi>" \
  --note "<why it matters>"
```

脚本会检查字段、拒绝同一 DOI 的重复条目，并在写入后重新验证 CSV。

### 4. 更新阅读资料

结构化索引不是完整阅读笔记。还应在对应专题 Markdown 中写明：

- 研究问题和任务。
- 数据、方法和评价指标。
- 可支持的流程环节。
- 与现有文献的关系。
- 不能由该文献推出的结论。

### 5. 记录到具体研究项目

若文献服务于当前项目，再追加一条 `literature` 类型研究记录，关联文献 DOI、阅读笔记和可应用位置。

### 6. 同步 GitHub

本地保存和验证成功后，才可同步 GitHub。同步完成后必须核对远端提交和关键文件存在；如果网络或授权失败，明确报告“本地已保存，GitHub 未同步”，不得笼统声称两边都已保存。

## 删除与更正

- 默认不删除旧文献，先寻找更可靠的版本或 DOI。
- 元数据错误应更正 CSV，并在研究记录中说明变更。
- 被撤稿、替代或不再适用的文献保留记录，并标记状态与原因。
- 不覆盖本地主库中的历史研究记录。
