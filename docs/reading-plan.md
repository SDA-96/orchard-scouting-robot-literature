# 阅读路线

## 半天：建立总体框架

1. *Advances in Perception, Autonomous Operation, and Collaborative Systems for Smart Orchard Robots*
2. 《智慧化果园关键生产技术研究现状与进展》
3. *A Review of High-Throughput Field Phenotyping Systems: Focusing on Ground Robots*
4. *Deep learning—Method overview and review of use for fruit detection and yield estimation*

完成标准：能够用自己的话画出从机器人平台到农艺分析的完整链路。

## 三天：补齐导航、建图与感知

第 1 天：

- 《果园智能化作业装备自主导航技术研究进展》
- *Perception and Localization Error Propagation and Robust Path-Tracking Control for Agricultural Machinery in Hilly Orchards*

第 2 天：

- *Realtime multi-RGBD SLAM framework for 3D reconstruction and phenotyping in large-scale apple orchards*
- 《果园果树建模关键技术研究现状、应用与发展趋势》

第 3 天：

- *MinneApple*
- *Deep Fruit Detection in Orchards*
- *3D Hierarchical Panoptic Segmentation in Real Orchard Environments Across Different Sensors*

完成标准：明确每个模块的输入、输出、评价指标和常见失败模式。

## 一周：形成实验方案

增加：

- *A review: research progress on intelligent technologies for orchard yield monitoring*
- *Deep learning for real-time fruit detection and orchard fruit load estimation*
- *Agrosense v2*
- *A collaborative robotic fleet for yield mapping and manual fruit harvesting assistance*
- *FruitTrackDB*
- *Robotics in Precision Agriculture: Task-, Platform-, and Evaluation-Oriented Review*

完成标准：写出一页实验设计，包括数据集、基线、消融实验、现场验证和评价指标。

## 一个月：进入可复现研究

1. 完整复现 MinneApple 上的一个检测或分割基线。
2. 将一个方法迁移到自己的果园视频。
3. 加入定位或多帧跟踪，评估重复计数。
4. 将单帧结果聚合到单树和树行尺度。
5. 加入三维定位或点云验证。
6. 用独立果园进行外部测试。
7. 将结果与产量或人工巡检记录比较。

最终成果建议至少包含：公开代码或配置、数据划分、标定参数、失败案例分析和现场复现记录。
