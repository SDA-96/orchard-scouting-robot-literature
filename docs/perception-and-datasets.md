# 感知方法与数据集

## 果实检测基础

### Deep Fruit Detection in Orchards

- 年份：2017
- 会议：IEEE ICRA
- DOI：[10.1109/ICRA.2017.7989417](https://doi.org/10.1109/ICRA.2017.7989417)
- 价值：较早系统研究果园场景、图像切块、迁移学习和多作物果实检测的工作。

### MinneApple: A Benchmark Dataset for Apple Detection and Segmentation

- 年份：2020
- 期刊：*IEEE Robotics and Automation Letters*
- DOI：[10.1109/LRA.2020.2965061](https://doi.org/10.1109/LRA.2020.2965061)
- 官方入口：[数据、代码与说明](https://rsn.umn.edu/MinneApple)
- 价值：苹果检测与多边形实例分割的经典基准，适合模型复现和公平比较。

## 多帧计数与果实负载

### Deep learning for real-time fruit detection and orchard fruit load estimation: benchmarking of MangoYOLO

- 年份：2019
- 期刊：*Precision Agriculture*
- DOI：[10.1007/s11119-019-09642-0](https://doi.org/10.1007/s11119-019-09642-0)
- 价值：连接实时果实检测、计数和果园果实负载估计。

## 系统级果园感知

### Agrosense v2: An AI-enabled system for precision orchard sensing and tree-level monitoring

- 年份：2026
- 期刊：*Computers and Electronics in Agriculture*
- DOI：[10.1016/j.compag.2026.111797](https://doi.org/10.1016/j.compag.2026.111797)
- 价值：不是单一检测器，而是从图像感知到树级监测的系统化框架。

## 三维点云语义理解

### 3D Hierarchical Panoptic Segmentation in Real Orchard Environments Across Different Sensors

- 年份：2025
- 会议：IEEE/RSJ IROS
- DOI：[10.1109/IROS60139.2025.11246899](https://doi.org/10.1109/IROS60139.2025.11246899)
- 官方数据：[HOPS Dataset](https://www.ipb.uni-bonn.de/data/hops/)
- 价值：真实苹果园、多传感器、层次化三维全景分割。

## 果实三维重建

### Process, challenges and solutions of fruit 3D reconstruction: A review

- 年份：2025
- 期刊：*Computers and Electronics in Agriculture*
- DOI：[10.1016/j.compag.2025.111068](https://doi.org/10.1016/j.compag.2025.111068)
- 价值：总结多视图、深度相机、NeRF 等果实三维重建路线及遮挡问题。

## 数据集选择建议

| 数据集 | 主要任务 | 优势 | 使用提醒 |
|---|---|---|---|
| MinneApple | 苹果检测、实例分割 | 标注成熟，配套评估代码 | 单作物，需验证跨果园迁移 |
| HOPS | 果园三维点云、层次化全景分割 | 多传感器、真实果园 | 3D 标注与计算成本较高 |
| FruitTrackDB | 果园导航、二维/三维感知 | RGB-D、LiDAR、RTK、IMU 同步 | 下载可能需要注册 |

## 公平比较清单

- 使用固定训练、验证、测试划分。
- 报告 mAP、IoU、计数误差和定位误差。
- 报告模型参数量、推理设备和 FPS。
- 在至少两个独立果园或季节上验证。
- 明确是否使用了测试场景数据进行预训练或微调。
