# 果园苹果检测数据审计与可视化分析报告

> - 项目：AI4S 工作流与数据分析项目（第三次课程作业）
> - 仓库：<https://github.com/SDA-96/orchard-scouting-robot-literature>
> - 在线报告：<https://sda-96.github.io/orchard-scouting-robot-literature/>
> - 生成日期：2026-12-15

## 1. 范围与问题

- **平台与任务**：地面果园巡检/巡天机器人感知分析；本阶段聚焦公开数据集的数据质量审计、目标尺度统计和探索性可视化，不涉及机器人硬件控制或模型训练。
- **果园、树行和时期**：使用 MinneApple 公开苹果图像数据中的 168 张图像子集；当前导出的边界框文件不含果园、树行、采集日期和品种字段，因此不做跨站点或跨季节比较。
- **研究对象与空间尺度**：单张 1280×720 像素图像中的单个苹果边界框，以及由框派生的图像级实例密度。
- **研究问题**：
  1. 这 168 张图像中的边界框标注是否完整、无重复且无越界？
  2. 单个苹果在图像中占多大，目标尺寸分布有什么特征？
  3. 每图实例数（密度）与单图平均框面积是否存在明显线性或单调关系？
  4. 这些观察与 MinneApple 原论文描述的全量数据背景是否一致，又有哪些不可直接比较之处？
- **结论适用范围**：仅适用于本仓库保存的 168 图边界框子集，用于课程方法演示和可复现描述统计；不能外推为 MinneApple 全量数据、果园产量、检测模型性能或跨果园泛化结论。

## 2. 数据与预处理

| 项目 | 内容 | 文件或版本 |
|---|---|---|
| 原始数据清单 | MinneApple 边界框子集：168 张图像，7,791 个框，图像尺寸 1280×720 | [analysis/data/minneapple_gt.txt](../analysis/data/minneapple_gt.txt) |
| 数据来源与版本 | 第三方仓库 `Sabro98/MinneApple_Detection`，提交 `459455e4d4e96c225d6def2e26dc672110c4b86d`，文件 `Locations/gt.txt` | [analysis/data/SOURCE.md](../analysis/data/SOURCE.md) |
| 文件完整性 | 输入 354,257 字节；SHA-256 为 `A1769451AC8D768D0C5653C8C27E254622BB60C0ADBAFBC0598B39E496F5E946`；7,791 行非空记录均可解析 | [analysis/results.json](../analysis/results.json) → `quality` |
| 标定与时间同步 | 不适用。当前数据只有边界框坐标，不含相机标定参数、时间戳或同步信息 | 记录为限制 |
| 重复与异常 | 重复框 0、越界框 0、宽高非正框 0、其他非法行 0、排除总行数 0 | [analysis/tables/filtered_rows.csv](../analysis/tables/filtered_rows.csv)（仅表头，无排除记录） |
| 标注检查 | 字段顺序为 `image,ymin,xmin,ymax,xmax`；所有坐标满足 0 ≤ ymin < ymax ≤ 720、0 ≤ xmin < xmax ≤ 1280 | [analysis/analyze_minneapple.py](../analysis/analyze_minneapple.py) |
| 数据划分 | 仅做全子集描述统计，未训练或评价模型，因此未建立训练/验证/测试划分 | 应用边界说明 |
| 预处理参数与脚本 | 无缩放、无筛选、无图像增强；宽 `xmax-xmin`、高 `ymax-ymin`、面积 `宽×高`；bootstrap 10,000 次，随机种子 20261215 | [analysis/analyze_minneapple.py](../analysis/analyze_minneapple.py) |

**口径说明**：边界框由社区仓库从实例掩膜像素值导出。脚本采用 `xmax - xmin` 与 `ymax - ymin` 的像素跨度口径，不额外做 `+1` 像素闭区间修正，也不对原始坐标缩放。该口径与目标检测框架中常见预测框评价口径不完全相同，因此本报告只用于子集内部一致性分析。

**过滤与偏差**：审计未排除任何记录，因此没有因清洗造成的额外选择偏差。但该 168 图子集本身是第三方从掩膜导出的非随机社区子集，并非论文完整 1,000 张图像；文件又不包含采集场景和日期元数据，仍可能存在来源单一或场景集中带来的选择偏差。

## 3. 探索性数据分析

### 3.1 数据组成

- **图像与实例规模**：168 张图像、7,791 个有效边界框。每图实例数最少 1 个、最多 121 个，均值 46.375、中位数 41.5、样本标准差 31.446。
- **分位数**：P25 = 21.75，P75 = 65.25，P95 = 108.65，P99 = 117.33；均值高于中位数 4.875 个，呈右偏并受高密度图像拉动。
- **边界框尺度**：
  - 宽度：均值 27.30 px、中位数 27 px、P95 43 px、范围 3–77 px。
  - 高度：均值 26.52 px、中位数 26 px、P95 42 px、范围 1–67 px。
  - 面积：均值 782.17 px²、中位数 675 px²、P95 1,692 px²、范围 8–4,544 px²。
- **尺寸分层**：
  - 小目标（面积 < 1,024 px²，约 32×32 px）：5,820 个，占 74.70%。
  - 中等目标（1,024 ≤ 面积 < 9,216 px²）：1,971 个，占 25.30%。
  - 大目标（面积 ≥ 9,216 px²）：0 个。
- **阈值敏感性**：面积 < 1,600 px²（40×40 px）的框共 7,284 个，占 93.49%；面积 < 2,500 px²（50×50 px）的框共 7,742 个，占 99.37%。
- **相对整图面积**：单框平均面积占 1280×720 整图的 0.08487%（约 0.085%）。
- **高密度图像**：实例数最高的图像为 `20150919_174151_image136.png`（121 个框），其次为 118、117、116、114 个框。
- **类别、遮挡和人工真值**：当前导出文件只包含单一目标类别（苹果）的边界框，没有类别标签变化、遮挡等级、果园/树行编号或人工计数校正信息。

### 3.2 密度与目标面积

以一张图像为观测单位（n = 168），计算每图实例数与单图平均框面积的关系：

- Pearson 相关系数：−0.0173。
- Spearman 秩相关系数：0.0252。
- 按实例数三等分后，低、中、高密度组的“单图平均框面积均值”分别为 776.78、806.05、772.15 px²。

这些系数都接近 0，未观察到该子集内“图像越拥挤、平均框就越小”的明显线性或单调关系。该结果是描述性观察，不等于证明两者独立，也不构成因果关系。

### 3.3 数据风险

- **缺失信息**：缺少 RGB 原图、传感器参数、采集地点、时间、品种、遮挡等级和标注置信度，无法分析光照、遮挡、外观或定位质量。
- **站点与季节混杂**：没有站点和日期元数据，无法检查跨果园、树行或季节的分布差异与数据泄漏。
- **近重复风险**：文件名中保留了部分采集批次前缀，但现有字段不足以确认多张图像是否来自同一棵树或同一连续采集序列，因此不据此建立训练/测试划分。
- **与论文全量口径差异**：本子集最高 121 个框，而论文报告全量数据每图 1–120 个实例；相差 1 个，可能与子集导出或掩膜边界处理有关，尚未核实具体原因，列为待查限制。
- **不能回答的问题**：不能估计检测/分割精度（如 AP/mAP）、不能校正遮挡造成的漏计、不能给出产量估计、不能评价跨果园泛化或机器人导航定位性能。

## 4. 方法

本项目实际调用仓库内自建技能 [skills/orchard-scouting-analysis/SKILL.md](../skills/orchard-scouting-analysis/SKILL.md)，并按 [references/data-analysis.md](../skills/orchard-scouting-analysis/references/data-analysis.md) 的数据预处理、数据质量检查和探索性分析步骤执行。调用过程与结果已写入 [research/INDEX.md](../research/INDEX.md) 和 [research/research-log.jsonl](../research/research-log.jsonl)。

| 模块 | 方法 | 文献来源或基线 | 输入 | 输出 | 配置版本 |
|---|---|---|---|---|---|
| 数据审计 | 逐行解析、非空/字段数检查、坐标合法性检查、重复框集合查重 | 自建 SKILL 数据质量约定 | `analysis/data/minneapple_gt.txt` | 审计计数与排除清单 | 脚本随仓库版本控制 |
| 预处理 | 坐标跨度转宽高和矩形面积；不缩放、不过滤 | 自建 SKILL 数据契约 | 7,791 个有效框 | `analysis/tables/box_metrics.csv` | `width=xmax-xmin`，`height=ymax-ymin` |
| 描述统计 | 均值、样本标准差、最小/最大值及 R-7 线性插值分位数 | 描述性统计 | 每图实例数及逐框指标 | `analysis/tables/metric_summary.csv` | 全量 168 图 / 7,791 框 |
| 不确定性 | 非参数 bootstrap 均值 95% 百分位区间，10,000 次重采样 | 随机种子 20261215 | 168 个图像级实例计数 | 均值 95% CI | 可复现重采样 |
| 尺寸分层 | 按 32×32 与 96×96 px² 面积阈值分层；统计 40×40、50×50 阈值覆盖率 | 自建 SKILL 目标尺寸检查 | 7,791 个框面积 | `size_classes.csv`、`histogram_data.csv` | 阈值写入脚本 |
| 密度关系 | 图像级 Pearson 与 Spearman 相关；按实例数三等分比较面积 | 探索性相关分析 | 168 行图像汇总 | 相关系数与分组表 | `density_groups.csv` |
| 定位/建图 | 未实施；当前数据无空间位置、激光雷达或轨迹记录 | 不适用 | — | — | — |
| 检测/分割/跟踪 | 未实施；当前数据无 RGB 原图且本次作业聚焦数据分析 | 不实施模型训练 | — | — | — |
| 三维/表型 | 未实施；无点云、多视图或标定参数 | 不适用 | — | — | — |
| 产量/健康分析 | 未实施；仅在报告中将“可见框”与“校正产量”严格区分 | 不适用 | — | — | — |
| 可视化与发布 | 静态 GitHub Pages + 原生 JavaScript/SVG 交互图表 | HTML/CSS/JS，无外部图表库 | `analysis/results-data.js` | `index.html`、`app.js`、`styles.css` | 随仓库版本控制 |

**与文献方法的差异**：MinneApple 原论文面向苹果检测与分割基准构建，全量数据可用于训练和评价检测/分割模型；本项目当前只复现了其公开边界框子集的数据审计与尺度分布分析，不训练检测模型，也不报告 AP、mAP、IoU 或推理速度等模型指标。

## 5. 结果

### 5.1 数据质量与覆盖

- 审计输入 7,791 行，全部有效；168 张图像全部被覆盖；重复、越界、非正尺寸和其他非法记录均为 0。
- 逐框派生表包含 7,791 行，逐图汇总表包含 168 行，统计口径可相互核对。
- 完整机器可读结果见 [analysis/results.json](../analysis/results.json)，可下载底表位于 [analysis/tables/](../analysis/tables/)。

### 5.2 定量结果与不确定性

| 指标 | 观测单位 | 样本量 | 均值 | 中位数 | 离散/区间 | 结果文件 |
|---|---|---:|---:|---:|---|---|
| 每图实例数 | 图像 | 168 | 46.38 | 41.50 | 标准差 31.45；范围 1–121；均值 95% bootstrap CI 41.62–51.26 | [metric_summary.csv](../analysis/tables/metric_summary.csv) |
| 边界框宽度 | 框 | 7,791 | 27.30 px | 27 px | P95 43 px；范围 3–77 px | [metric_summary.csv](../analysis/tables/metric_summary.csv) |
| 边界框高度 | 框 | 7,791 | 26.52 px | 26 px | P95 42 px；范围 1–67 px | [metric_summary.csv](../analysis/tables/metric_summary.csv) |
| 边界框面积 | 框 | 7,791 | 782.17 px² | 675 px² | P95 1,692 px²；范围 8–4,544 px² | [metric_summary.csv](../analysis/tables/metric_summary.csv) |
| 平均框面积占整图 | 图像/框汇总 | 7,791 | 0.08487% | — | 按 1280×720 图像面积计算 | [results.json](../analysis/results.json) → `summary.mean_area_percent_of_image` |
| 小目标占比（<32×32 px²） | 框 | 7,791 | — | — | 5,820 / 7,791 = 74.70% | [size_classes.csv](../analysis/tables/size_classes.csv) |
| 图像密度与平均框面积 Pearson r | 图像 | 168 | — | — | −0.0173 | [results.json](../analysis/results.json) → `density_analysis` |
| 图像密度与平均框面积 Spearman ρ | 图像 | 168 | — | — | 0.0252 | [results.json](../analysis/results.json) → `density_analysis` |

说明：bootstrap 区间只反映在当前 168 图子集内对图像级均值抽样波动的不确定性，不包含社区子集选择偏差，也不代表对 MinneApple 全量数据的置信区间。

### 5.3 可视化与交互结果

在线报告 [index.html](../index.html) 提供以下可交互功能，全部数据由 `analysis/results-data.js` 注入，不依赖外部 CDN 或服务器：

1. 四个核心数字卡片与三项结论摘要。
2. 每图实例数、宽度、高度、面积四类直方图切换。
3. 面积阈值滑块与 0、1,024、1,600、2,500 px² 快捷预设，实时显示保留框数与占比。
4. 每图实例数与单图平均框面积的散点图、分组对照和悬停提示。
5. TOP 高密度图像排行与 168 图可搜索、可排序明细表。
6. 与论文全量数据的并排核对、限制说明和一键复现材料入口。

### 5.4 与论文全量数据的对照

| 项目 | MinneApple 原论文（全量 1,000 图） | 本仓库分析（168 图子集） | 可比性说明 |
|---|---|---|---|
| 图像数量 | 1,000 张（670 训练 / 331 测试） | 168 张 | 非同一数据规模，不能直接复现论文全量 |
| 标注实例数 | 超过 41,000（论文表格 41,325） | 7,791 个框 | 当前为社区导出的边界框子集 |
| 每图实例数 | 1–120，均值 41.2 | 1–121，均值 46.38、中位数 41.5 | 均值方向接近，但最高值与子集分布存在差异 |
| 分辨率 | 1280×720 | 1280×720 | 一致 |
| 典型目标尺寸 | 论文报告约 40×40 px，约占原图 0.17% | 平均宽 27.30 px、高 26.52 px；平均框面积占原图 0.085% | 当前子集目标更小；坐标导出和面积口径可能不同，不宜据此断言全量分布 |
| 任务目标 | 苹果检测与分割基准 | 数据审计、尺度分布与可视化 | 当前不训练模型、不报告 AP/mAP |

文献信息：Nicolai Häni, Pravakar Roy, Volkan Isler. *MinneApple: A Benchmark Dataset for Apple Detection and Segmentation.* IEEE Robotics and Automation Letters, 5(2): 852–858, 2020. DOI: [10.1109/LRA.2020.2965061](https://doi.org/10.1109/LRA.2020.2965061)，arXiv: [1909.06441](https://arxiv.org/abs/1909.06441)。

### 5.5 失败案例与边界

- 本分析未运行检测模型，因此没有漏检、误检或重复计数案例。
- 数据审计未发现格式错误、重复框或越界框，因此没有可报告的清洗失败样本。
- 现有数据无法检验遮挡、曝光、模糊、风动、定位漂移或跨季节退化；这些均标记为未验证，不写入结论。
- 每图最高 121 个框与论文全量上限 120 相差 1，原因尚未核实，已作为数据和口径限制保留，而不是擅自修改原始数据。

## 6. 研究结论

| 结论 | 结论等级 | 支撑结果 | 文献背景 | 不确定性 | 限制 | 下一步 |
|---|---|---|---|---|---|---|
| 该 168 图子集的标注结构完整，7,791 个框均通过重复、越界和尺寸合法性检查 | 描述 | [results.json](../analysis/results.json) → `quality`；[filtered_rows.csv](../analysis/tables/filtered_rows.csv) | 数据质量检查是分析前置步骤 | 未发现格式异常，但无原图可核对标注真值完整性 | 无 RGB、无人工复核记录 | 获取官方全量数据与 RGB 图像后进行标注抽查 |
| 每图实例数呈右偏高密度分布：均值 46.38、中位数 41.50、范围 1–121，均值 95% bootstrap CI 为 41.62–51.26 | 描述 | [metric_summary.csv](../analysis/tables/metric_summary.csv)；[image_summary.csv](../analysis/tables/image_summary.csv) | 论文全量均值为 41.2、范围 1–120 | CI 仅覆盖本子集抽样波动，不覆盖子集选择偏差 | 社区导出子集、非随机；最高值差 1 未解释 | 核对导出脚本与上游掩膜，验证 121 框图像 |
| 目标以极小尺度为主：74.70% 的框面积 < 1,024 px²，93.49% < 1,600 px²，平均框面积仅占整图 0.08487% | 描述 | [size_classes.csv](../analysis/tables/size_classes.csv)；[results.json](../analysis/results.json) → `summary` | 论文描述典型目标约 40×40 px、占整图约 0.17% | 该子集均值比论文典型值更小，口径可能不完全一致 | 坐标由掩膜导出，跨来源比较非严格同口径 | 在统一边界框计算口径下复现官方全量统计 |
| 子集内每图实例数与单图平均框面积没有明显线性或单调关系（Pearson −0.0173；Spearman 0.0252） | 描述/探索性 | [results.json](../analysis/results.json) → `density_analysis`；[density_groups.csv](../analysis/tables/density_groups.csv) | 本问题为本次探索性分析问题 | 样本量 168；仅描述相关，不能证明独立或因果 | 无法控制果园、树行、季节和相机距离等混杂因素 | 加入场景元数据后开展分层或混合效应分析 |
| 本项目完成从自建 SKILL 到可复现数据和交互报告的完整闭环，但不构成检测模型性能结论 | 方法/工程 | [analysis/analyze_minneapple.py](../analysis/analyze_minneapple.py)；[index.html](../index.html)；[research/INDEX.md](../research/INDEX.md) | AI4S 工作流强调可追溯、可复现与证据边界 | 结果依赖输入子集与脚本口径 | 未训练模型、未报告 AP/mAP | 在官方全量数据上扩展检测基线与系统级评价 |

## 7. 复现清单

- **原始数据索引**：[analysis/data/minneapple_gt.txt](../analysis/data/minneapple_gt.txt)，来源说明与 SHA-256 见 [analysis/data/SOURCE.md](../analysis/data/SOURCE.md)。
- **清洗后索引**：当前审计无排除行，[analysis/tables/filtered_rows.csv](../analysis/tables/filtered_rows.csv) 仅保留表头；所有有效框见 [analysis/tables/box_metrics.csv](../analysis/tables/box_metrics.csv)。
- **数据划分文件**：不适用，本次不训练模型；详见第 2 节边界说明。
- **标定文件**：不适用，当前数据不含相机标定。
- **配置文件**：固定参数写在 [analysis/analyze_minneapple.py](../analysis/analyze_minneapple.py) 内（图像尺寸 1280×720、bootstrap 10,000 次、随机种子 20261215、面积分层阈值 1024/9216 px²）。
- **代码版本**：以本仓库 Git 提交历史为准；分析脚本、页面和报告随同一提交发布。
- **模型版本**：无（未训练、未调用检测模型）。
- **运行命令**：

  ```bash
  python analysis/analyze_minneapple.py
  ```

  也可显式指定参数：

  ```bash
  python analysis/analyze_minneapple.py --bootstrap 10000 --seed 20261215
  ```

- **图表底表与脚本**：脚本见 [analysis/analyze_minneapple.py](../analysis/analyze_minneapple.py)；底表见 [analysis/tables/](../analysis/tables/)；完整机器可读结果见 [analysis/results.json](../analysis/results.json) 与 [analysis/results-data.js](../analysis/results-data.js)。
- **评价脚本**：本次为描述统计与审计，无模型评价脚本；统计输出由同一分析脚本生成。
- **失败样本清单**：无格式失败样本；模型失败案例不适用（未训练模型）。
- **研究调用记录**：[research/INDEX.md](../research/INDEX.md)、[research/research-log.jsonl](../research/research-log.jsonl)。
- **在线页面**：根目录 [index.html](../index.html)、[styles.css](../styles.css)、[app.js](../app.js)、`.nojekyll`。

## 8. 已知限制与后续计划

1. **数据范围**：当前仅使用 168 图社区导出子集；下一步应核对官方 MinneApple 发布包，在确认许可与存储空间后获取全量 1,000 图和 RGB 图像。
2. **口径核对**：核对第三方掩膜转边界框脚本，解释 `xmax-xmin` 与闭区间框宽差异，并复核最高 121 框图像。
3. **模型评价**：本次明确不训练模型，因此不报告 AP、mAP、IoU、精确率、召回率或推理延迟；若课程后续要求模型实验，应按图像/场景隔离训练与测试并补齐系统级指标。
4. **场景与不确定性**：补充采集地点、日期、品种、遮挡和光照元数据后，再开展跨果园/跨季节分层分析。
5. **结论边界**：所有统计结论仅针对当前子集，不将文献背景数字当作本项目实验结果。

## 9. 参考文献与数据链接

1. Häni, N., Roy, P., & Isler, V. (2020). *MinneApple: A Benchmark Dataset for Apple Detection and Segmentation.* IEEE Robotics and Automation Letters, 5(2), 852–858. DOI: [10.1109/LRA.2020.2965061](https://doi.org/10.1109/LRA.2020.2965061)。
2. MinneApple 官方代码仓库：<https://github.com/nicolaihaeni/MinneApple>。
3. MinneApple 数据发布入口：<https://conservancy.umn.edu/handle/11299/206575>。
4. 本仓库使用的边界框导出仓库：<https://github.com/Sabro98/MinneApple_Detection>（提交 `459455e4d4e96c225d6def2e26dc672110c4b86d`）。
5. 本项目自建技能：[skills/orchard-scouting-analysis/SKILL.md](../skills/orchard-scouting-analysis/SKILL.md)。
