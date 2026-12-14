# 核心文献与用途映射

文献清单优先选择果园巡检、导航、表型、感知、产量与系统评价直接相关的工作。引用前核对正式出版信息，不要把综述中的二手结论写成原始论文结论。

## 完整工作流与平台

| 文献 | 年份/来源 | 适用位置 |
|---|---|---|
| [Advances in Perception, Autonomous Operation, and Collaborative Systems for Smart Orchard Robots](https://doi.org/10.3390/app16168046) | 2026, *Applied Sciences* | 感知、自主作业、协同系统和评价的全流程入口 |
| [智慧化果园关键生产技术研究现状与进展](https://doi.org/10.13925/j.cnki.gsxb.20240540) | 2025，《果树学报》 | 中文果园巡检、管理、采摘与多机协同综述 |
| [果园自主移动机器人研究现状及发展趋势](https://doi.org/10.13733/j.jcam.issn.2095-5553.2025.06.018) | 2025，《中国农机化学报》 | 巡检、运输、除草、采摘平台定位 |
| [A Review of High-Throughput Field Phenotyping Systems: Focusing on Ground Robots](https://doi.org/10.34133/2022/9760269) | 2022, *Plant Phenomics* | 地面表型平台、传感器、导航和性状提取 |
| [Robotics in Precision Agriculture: Task-, Platform-, and Evaluation-Oriented Review](https://doi.org/10.3390/robotics15040081) | 2026, *Robotics* | 任务、平台和系统级评价框架 |

## 导航、定位与建图

| 文献 | 年份/来源 | 适用位置 |
|---|---|---|
| [果园智能化作业装备自主导航技术研究进展](https://doi.org/10.6041/j.issn.1000-1298.2024.04.001) | 2024，《农业机械学报》 | 树行导航、路径规划和控制 |
| [Perception and Localization Error Propagation and Robust Path-Tracking Control for Agricultural Machinery in Hilly Orchards](https://doi.org/10.3390/s26154940) | 2026, *Sensors* | 丘陵果园误差传播与鲁棒跟踪 |
| [Realtime multi-RGBD SLAM framework for 3D reconstruction and phenotyping in large-scale apple orchards](https://doi.org/10.1016/j.compag.2025.111170) | 2026, *Computers and Electronics in Agriculture* | 多 RGB-D、果园尺度 SLAM 与表型 |
| [3D Semantic Map Reconstruction for Orchard Environments Using Multi-Sensor Fusion](https://doi.org/10.3390/agriculture16040455) | 2026, *Agriculture* | 多传感器三维语义地图 |
| [LiDAR in precision agriculture for orchards and perennial tree crops](https://doi.org/10.1016/j.compag.2026.112049) | 2026, *Computers and Electronics in Agriculture* | LiDAR 平台、点云算法和工作流 |
| [FruitTrackDB](https://doi.org/10.1007/s11370-026-00702-9) | 2026, *Intelligent Service Robotics* | 多传感器果园导航与感知数据集 |

## 感知、检测与数据集

| 文献 | 年份/来源 | 适用位置 |
|---|---|---|
| [Deep Fruit Detection in Orchards](https://doi.org/10.1109/ICRA.2017.7989417) | 2017, IEEE ICRA | 图像切块、迁移学习和果园果实检测经典方法 |
| [MinneApple](https://doi.org/10.1109/LRA.2020.2965061) | 2020, *IEEE RA-L* | 苹果检测与实例分割基准；[官方数据入口](https://rsn.umn.edu/MinneApple) |
| [Deep learning—Method overview and review of use for fruit detection and yield estimation](https://doi.org/10.1016/j.compag.2019.04.017) | 2019, *Computers and Electronics in Agriculture* | 果实检测和产量估计算法谱系 |
| [MangoYOLO](https://doi.org/10.1007/s11119-019-09642-0) | 2019, *Precision Agriculture* | 实时检测、计数与果实负载估计 |
| [Agrosense v2](https://doi.org/10.1016/j.compag.2026.111797) | 2026, *Computers and Electronics in Agriculture* | 面向单树监测的系统级果园感知 |
| [3D Hierarchical Panoptic Segmentation in Real Orchard Environments Across Different Sensors](https://doi.org/10.1109/IROS60139.2025.11246899) | 2025, IROS | 三维点云语义/全景分割；[HOPS 数据](https://www.ipb.uni-bonn.de/data/hops/) |
| [Process, challenges and solutions of fruit 3D reconstruction](https://doi.org/10.1016/j.compag.2025.111068) | 2025, *Computers and Electronics in Agriculture* | 果实三维重建的遮挡、光照和多视角问题 |

## 三维表型、产量与健康

| 文献 | 年份/来源 | 适用位置 |
|---|---|---|
| [果园果树建模关键技术研究现状、应用与发展趋势](https://doi.org/10.11975/j.issn.1002-6819.202604119) | 2026，《农业工程学报》 | 果树建模数据、配准、补全和部署 |
| [A review: research progress on intelligent technologies for orchard yield monitoring](https://doi.org/10.3389/fpls.2026.1879872) | 2026, *Frontiers in Plant Science* | 多模态产量监测与计数 |
| [A collaborative robotic fleet for yield mapping and manual fruit harvesting assistance](https://doi.org/10.1016/j.compag.2025.110351) | 2025, *Computers and Electronics in Agriculture* | 产量地图与作业闭环 |
| [Geo-Referenced Factor-Graph SLAM for Orchard-Scale 3D Apple Reconstruction and Yield Estimation](https://doi.org/10.3390/agriculture16070764) | 2026, *Agriculture* | SLAM、三维重建和产量估计完整链路 |
| [Advanced technologies for precision tree fruit disease management](https://doi.org/10.1016/j.compag.2024.109704) | 2025, *Computers and Electronics in Agriculture* | UAV、UGV、传感器和病害巡检 |

## 选择规则

- 总体规划优先使用综述，但要回到原始论文核对方法和数字。
- 检测/分割任务至少选择一个公开数据集和一篇同任务强基线。
- 果园尺度系统优先参考同时报告感知、导航或农艺结果的论文。
- 2025–2026 年新论文用于前沿跟踪，经典论文用于方法稳定性和背景论证。
- 不引用无法核对题名、作者、年份或 DOI 的条目。

## 方法依据与结论边界

| 研究环节 | 可使用的文献依据 | 不得据此直接推出的结论 |
|---|---|---|
| 果实检测/分割 | Deep Fruit Detection in Orchards、MinneApple | 文献指标不等于当前果园测试结果 |
| 计数与负载 | MangoYOLO、orchard yield monitoring review | 可见果实计数不等于实际产量 |
| 三维建图与表型 | multi-RGBD SLAM、HOPS、fruit 3D reconstruction review | 效果图不等于尺度或表型精度 |
| 全园分析 | Geo-Referenced Factor-Graph SLAM、robotic fleet、Agrosense v2 | 单站点流程不等于跨果园泛化 |
| 系统评价 | Evaluation-oriented robotics review | 高 mAP 不等于系统可靠或可部署 |

方法复现时记录：

- 使用的论文、数据集和官方代码版本。
- 与原文一致或不同的输入、训练、阈值和评价脚本。
- 当前项目实际测试数据、划分、真值和结果文件。
- 文献报告结果与当前项目结果的独立来源。

不能用文献中的方法名称替代方法细节，也不能用文献中的结论替代当前数据证据。
