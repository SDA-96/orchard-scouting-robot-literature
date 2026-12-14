# 产量、病虫害与树体健康

## 产量监测综述

### A review: research progress on intelligent technologies for orchard yield monitoring

- 年份：2026
- 期刊：*Frontiers in Plant Science*
- DOI：[10.3389/fpls.2026.1879872](https://doi.org/10.3389/fpls.2026.1879872)
- 价值：覆盖果实计数、作物负载、多模态感知、点云分析与品质评价。

## 从检测到负载估计

### Deep learning for real-time fruit detection and orchard fruit load estimation: benchmarking of MangoYOLO

- 年份：2019
- 期刊：*Precision Agriculture*
- DOI：[10.1007/s11119-019-09642-0](https://doi.org/10.1007/s11119-019-09642-0)
- 价值：展示从检测精度推进到果实负载估计的方法路线。

## 产量地图与作业闭环

### A collaborative robotic fleet for yield mapping and manual fruit harvesting assistance

- 年份：2025
- 期刊：*Computers and Electronics in Agriculture*
- DOI：[10.1016/j.compag.2025.110351](https://doi.org/10.1016/j.compag.2025.110351)
- 价值：连接机器人感知、产量地图和后续采收作业。

### Geo-Referenced Factor-Graph SLAM for Orchard-Scale 3D Apple Reconstruction and Yield Estimation

- 年份：2026
- 期刊：*Agriculture*
- DOI：[10.3390/agriculture16070764](https://doi.org/10.3390/agriculture16070764)
- 价值：将地理参考 SLAM、果园尺度三维重建和产量估计连接为完整流程。

## 病虫害与树体健康

### Advanced technologies for precision tree fruit disease management: A review

- 年份：2025
- 期刊：*Computers and Electronics in Agriculture*
- DOI：[10.1016/j.compag.2024.109704](https://doi.org/10.1016/j.compag.2024.109704)
- 价值：覆盖 UAV、UGV、传感器、机器学习、病害巡检和管理决策。

## 分析层建议

从感知结果到农艺结论，建议保留以下中间量：

1. 可见目标数量。
2. 遮挡比例与校正系数。
3. 单树聚合值。
4. 树行或地块尺度外推值。
5. 置信区间和采样覆盖率。
6. 与人工实测或产量记录之间的误差。

这样做可以把“计数模型”和“产量预测模型”解耦，便于定位误差来源。
