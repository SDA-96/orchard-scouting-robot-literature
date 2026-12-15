# 果园巡天机器人分析工作流文献库与 AI4S 项目

## AI4S 工作流与数据分析项目（第三次作业）

- **在线交互报告（GitHub Pages）**：<https://sda-96.github.io/orchard-scouting-robot-literature/>
- **完整分析报告**：[docs/ai4s-project-report.md](docs/ai4s-project-report.md)
- **实际调用的自建技能**：[skills/orchard-scouting-analysis/SKILL.md](skills/orchard-scouting-analysis/SKILL.md)
- **可复现分析脚本**：[analysis/analyze_minneapple.py](analysis/analyze_minneapple.py)
- **数据来源与版本**：[analysis/data/SOURCE.md](analysis/data/SOURCE.md)
- **完整结果与图表底表**：[analysis/results.json](analysis/results.json)、[analysis/tables/](analysis/tables/)
- **实际调用与研究过程记录**：[research/INDEX.md](research/INDEX.md)

本项目实际调用仓库内自建的 `orchard-scouting-analysis` 技能，对 MinneApple 公开的 168 图边界框子集（7,791 个果实框）完成数据质量审计、预处理、描述统计、目标面积分层、bootstrap 均值区间、密度相关性分析与交互可视化。分析脚本只使用 Python 标准库，一条命令即可重跑：

```bash
python analysis/analyze_minneapple.py
```

项目边界：当前数据是社区导出的 168 图子集，不是 MinneApple 论文全量 1,000 张图像；不包含原始 RGB 图像，未训练检测模型，因此不报告 AP/mAP 等模型性能。所有结论仅适用于该子集，限制与复现清单见完整报告。

---

面向地面果园巡检/巡天机器人的研究资料索引，覆盖机器人平台、自主导航、定位建图、多模态感知、三维表型、产量估计、树体健康和系统评价。

> 适用范围：默认指地面果园巡检机器人。如果研究对象是植保无人机或航空遥感平台，导航与平台部分需要替换，但感知、数据集、产量和健康分析部分仍可复用。

## 推荐工作流

```text
任务定义
  -> 平台与任务载荷
  -> 覆盖路径与数据采集
  -> 定位、SLAM 与语义地图
  -> 目标检测、分割与跟踪
  -> 三维重建与表型提取
  -> 产量、病虫害与长势分析
  -> 系统级评价与田间验证
```

每一步的输入、输出和建议指标见 [工作流说明](docs/workflow.md)。

## 先读这 8 篇

1. [Advances in Perception, Autonomous Operation, and Collaborative Systems for Smart Orchard Robots](https://doi.org/10.3390/app16168046)，*Applied Sciences*, 2026。
2. [智慧化果园关键生产技术研究现状与进展](https://doi.org/10.13925/j.cnki.gsxb.20240540)，《果树学报》，2025。
3. [果园智能化作业装备自主导航技术研究进展](https://doi.org/10.6041/j.issn.1000-1298.2024.04.001)，《农业机械学报》，2024。
4. [A Review of High-Throughput Field Phenotyping Systems: Focusing on Ground Robots](https://doi.org/10.34133/2022/9760269)，*Plant Phenomics*, 2022。
5. [Deep learning—Method overview and review of use for fruit detection and yield estimation](https://doi.org/10.1016/j.compag.2019.04.017)，*Computers and Electronics in Agriculture*, 2019。
6. [MinneApple: A Benchmark Dataset for Apple Detection and Segmentation](https://doi.org/10.1109/LRA.2020.2965061)，*IEEE Robotics and Automation Letters*, 2020。
7. [A review: research progress on intelligent technologies for orchard yield monitoring](https://doi.org/10.3389/fpls.2026.1879872)，*Frontiers in Plant Science*, 2026。
8. [Agrosense v2: An AI-enabled system for precision orchard sensing and tree-level monitoring](https://doi.org/10.1016/j.compag.2026.111797)，*Computers and Electronics in Agriculture*, 2026。

## 按专题阅读

| 专题 | 文档 | 主要内容 |
|---|---|---|
| 核心综述 | [core-reviews.md](docs/core-reviews.md) | 全流程、平台、导航、表型与产量综述 |
| 导航与建图 | [navigation-and-mapping.md](docs/navigation-and-mapping.md) | 果园导航、SLAM、LiDAR、语义地图 |
| 感知与数据集 | [perception-and-datasets.md](docs/perception-and-datasets.md) | 果实检测、分割、跟踪、公开数据集 |
| 产量与健康 | [yield-and-health.md](docs/yield-and-health.md) | 果实计数、负载估计、产量地图、病虫分析 |
| 评价与复核 | [evaluation.md](docs/evaluation.md) | 系统级评价指标、复现实验和引用检查 |
| 阅读路线 | [reading-plan.md](docs/reading-plan.md) | 半天、一周和一个月三种读法 |

## 本地主库与 GitHub 镜像

固定的本地主库：

```text
C:\Users\116机房教师端\Documents\Codex\orchard-scouting-robot-literature
```

GitHub 仓库作为镜像。后续新增文献时，应先核对来源，再写入本地 `data/literature.csv` 和对应专题页面；只有本地写入与校验成功后，才同步 GitHub。

本地文献记录可通过个人技能中的 `scripts/literature_index.py` 查重、校验和追加。无法确认的元数据不得猜测。

## 个人 Codex 技能

仓库中的 [skills/orchard-scouting-analysis](skills/orchard-scouting-analysis/SKILL.md) 是可安装到个人 Codex 技能目录的完整分析技能，覆盖：

- 数据清单、质量检查、预处理和数据划分。
- 探索性数据分析、数据泄漏检查和可视化。
- 导航、建图、感知、三维表型、产量和健康分析。
- 方法评价、证据表、研究结论和可复现报告。
- 长期研究记忆、实验记录、结果记录、技术决策和下一步跟踪。
- 本地优先的文献入库、DOI 查重和 GitHub 镜像同步规范。

技能内含一个无第三方依赖的研究日志脚本。初始化后会在具体研究项目中建立 `research/` 目录，包括人可阅读的 `INDEX.md`、结构化事件源 `research-log.jsonl`，以及实验、决策、文献、数据和笔记记录。

安装时可将整个 `skills/orchard-scouting-analysis` 目录复制到：

```text
~/.codex/skills/orchard-scouting-analysis
```

之后可在新任务中通过 `$orchard-scouting-analysis` 显式调用。

## 机器可读清单

[data/literature.csv](data/literature.csv) 包含 23 条记录，可按 `priority`、`stage`、`year`、`type` 排序，并可直接导入表格软件。

## 文献选择原则

- 优先收录与果园巡检/表型分析直接相关的综述。
- 同时保留经典方法论文和近三年的系统级工作。
- 数据集条目尽量附官方下载入口。
- 综述用于建立框架，原始论文用于方法复现，系统论文用于实验设计。
- 新近论文的引用影响力可能仍在积累，使用时应同时参考经典工作。

## 维护方式

新增文献时同步更新以下内容：

1. 对应的专题 Markdown 页面。
2. `data/literature.csv`。
3. 如果改变了首读清单，同时更新本 README。

资料整理日期：2026-12-14。
