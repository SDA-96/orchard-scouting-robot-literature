---
name: orchard-scouting-analysis
description: "Plan, implement, review, record, or resume end-to-end analysis workflows for ground-based orchard scouting/survey robots, including a local-first literature archive, persistent research logs, data quality checks, preprocessing, exploratory data analysis, visualization, navigation and mapping, perception, 3D phenotyping, yield and tree-health analysis, field evaluation, and evidence-based conclusions. Use for orchard inspection, monitoring, survey, or phenotyping robot projects; exclude generic agricultural robotics when orchard monitoring is not central."
---

# 果园巡天机器人分析

把模糊的果园巡检/巡天机器人需求转化为可执行、可验证的分析项目。除非用户明确指定航空遥感，默认研究对象是地面机器人。回复使用用户当前语言。

## 先检查项目边界

在提出算法前，先确认或从项目文件中查明：

- 平台是地面机器人、无人机，还是固定传感平台。
- 目标是巡检、表型、产量、病虫害、长势，还是系统集成。
- 空间尺度是果实、单树、树行、地块或全园；时间尺度是单次还是多时相。
- 输出给谁使用，允许的定位、计数和产量误差是多少。
- 项目处于方案设计、数据整理、算法实现、实验复现还是论文/报告撰写阶段。

能从仓库、数据或配置中确认的内容直接检查，不要重复询问。只有会改变技术路线且无法合理推断的信息才提问。

## 分析主线

按以下依赖顺序推进，允许按项目现状跳读，但不要跳过数据约定、数据质量、评价口径和结论证据：

1. **任务与验收**：定义目标对象、空间/时间尺度、最终输出和通过条件。
2. **平台与数据契约**：确认传感器、标定、时间同步、坐标系统、采集频率和存储格式。
3. **预处理与质量检查**：建立数据清单，检查损坏文件、重复样本、缺失字段、标定和时间同步，冻结数据划分。
4. **探索性数据分析**：按果园、树行、日期、传感器、类别和数据划分检查分布、缺失、异常、覆盖与泄漏风险。
5. **覆盖与导航**：明确覆盖路径、定位来源、SLAM、避障和重复观测策略。
6. **感知与关联**：检测、分割、跟踪、三维定位和跨帧去重。
7. **三维与表型**：点云/网格/多视图重建，尺寸、结构、花果量等指标提取。
8. **农艺分析**：可见计数、遮挡校正、树级聚合、产量/健康等级和地图输出。
9. **可视化与结论**：保存计算表和图，按证据层级形成描述性、比较性或泛化性结论。
10. **评价与验证**：模块指标、系统指标、跨果园/季节测试和失败案例分析。
11. **研究记忆**：把规格、计划、约束、状态、实验、结果、决策和下一步持续写入项目内记录。

实施时优先建立最小闭环：原始数据 → 清洗后的数据清单 → 可检查的中间结果 → 单树聚合 → 指标与图 → 证据表 → 结论。先使用简单基线跑通数据契约，再引入更强模型或传感器融合。

## 必须保持的判断

- 区分“检测到的可见果实”和“校正后的产量估计”。
- 区分在线/边缘实时结果与离线高精度分析。
- 以果园、树行、日期或季节划分训练和测试，禁止同一场景多视角泄漏。
- 定位误差会传递到果实三维位置、跨帧去重和产量地图，必须单独评价。
- 报告 mAP 之外，还要报告计数、定位、覆盖率、吞吐、能耗和农艺误差中与任务相关的部分。
- 文献综述用于框架和证据，原始论文用于方法与复现；不要虚构数字、结论或 DOI。
- 任何研究结论都必须能追溯到实际输入数据、明确的方法、固定的评价口径和可复核的结果文件。缺少其中任一项时，只能提出假设、探索性观察或下一步验证计划。
- 文献中的性能数字只能作为已发表方法的背景证据，不能替代当前项目在自身测试集上的结果。
- 会话历史不是研究状态的唯一来源。恢复项目时先读取持久化规格、计划、研究索引和最近记录。
- 记录研究历史时追加新记录，不覆盖旧记录；被新证据替代的结论标记为 `superseded`。
- 文献库以本地目录为正式主库；先完成本地查重、保存和校验，再同步 GitHub。未确认远端提交时不得声称两边都已保存。

## 按需读取资源

- 制定完整方案、设计代码模块或拆解研究任务时，读取 [references/workflow.md](references/workflow.md)。
- 执行数据预处理、数据探索、制作分析图表或撰写数据审计报告时，读取 [references/data-analysis.md](references/data-analysis.md)。
- 需要选文献、写综述、论证方法或制作开题材料时，读取 [references/literature.md](references/literature.md)。
- 添加、更正、查重或同步后续文献时，读取 [references/literature-management.md](references/literature-management.md)。
- 设计实验、数据划分、指标或审阅结果时，读取 [references/evaluation.md](references/evaluation.md)。
- 开始新研究、追加实验/结果/决策、恢复长期项目或总结研究进展时，读取 [references/research-log.md](references/research-log.md)。
- 用户需要可填写的新项目计划时，复制并调整 [assets/analysis-plan-template.md](assets/analysis-plan-template.md)。
- 用户需要从结果形成研究结论或撰写分析报告时，复制并调整 [assets/analysis-report-template.md](assets/analysis-report-template.md)。
- 用户需要手动填写单条研究记录时，复制并调整 [assets/research-record-template.md](assets/research-record-template.md)。

## 交付形态

- 方案请求：给出任务定义、数据契约、预处理与 EDA 计划、模块图、基线、实验设计、可视化清单、风险和里程碑。
- 实现请求：先检查现有项目，再实现最小闭环；提供可运行代码、配置、清洗日志、图表底表和验证结果。
- 评审请求：按证据逐项指出数据泄漏、标定缺失、错误指标、不可复现设置和过度结论。
- 写作请求：先形成证据表，再组织论文/报告；区分数据观察、方法结果、文献证据、推断和未验证假设。
- 记录请求：先读取已有研究索引和相邻记录，再调用 [scripts/research_log.py](scripts/research_log.py) 追加结构化记录；不要覆盖历史或编造缺失结果。
- 文献入库请求：先核对来源，再调用 [scripts/literature_index.py](scripts/literature_index.py) 写入本地主库；随后更新专题笔记。只有用户要求或既有同步约定存在时才更新 GitHub。

完成前检查：输入、输出、坐标系统、时间同步、数据划分、预处理版本、图表底表、评价指标、证据来源、研究记录和失败案例是否都能被复现者找到。
