# MinneApple 168 图边界框子集：数据来源与使用说明

## 文件

- 仓库内副本：`analysis/data/minneapple_gt.txt`
- 记录数：7,791 个边界框，覆盖 168 张图像
- 文件大小：354,257 字节
- SHA-256：`A1769451AC8D768D0C5653C8C27E254622BB60C0ADBAFBC0598B39E496F5E946`

## 原始来源

该标注文件来自第三方公开仓库 [Sabro98/MinneApple_Detection](https://github.com/Sabro98/MinneApple_Detection)，路径为 `Locations/gt.txt`，获取版本为提交：

```text
459455e4d4e96c225d6def2e26dc672110c4b86d
```

根据该仓库 README 与 `get_gt.py`，该文件由 168 张 MinneApple 图像的实例掩膜像素值提取边界框得到。文件字段顺序为：

```text
image.png,ymin,xmin,ymax,xmax
```

坐标范围对应 `1280 × 720` 图像。分析脚本将框跨度定义为：

```text
width  = xmax - xmin
height = ymax - ymin
area   = width × height
```

这是基于给定边界坐标的像素跨度口径；不额外做 `+1` 像素的闭区间修正，也不对原始标注做缩放或筛选。

## 上游论文与数据发布方

- 论文：Nicolai Häni, Pravakar Roy, Volkan Isler. **MinneApple: A Benchmark Dataset for Apple Detection and Segmentation.** *IEEE Robotics and Automation Letters*, 5(2): 852–858, 2020.
- DOI：[10.1109/LRA.2020.2965061](https://doi.org/10.1109/LRA.2020.2965061)
- arXiv：[1909.06441](https://arxiv.org/abs/1909.06441)
- 官方代码：[nicolaihaeni/MinneApple](https://github.com/nicolaihaeni/MinneApple)
- 数据发布入口：[University of Minnesota Conservancy](https://conservancy.umn.edu/handle/11299/206575)

论文报告的全量数据包含 1000 张 `1280 × 720` 图像、超过 41,000 个果实实例，划分为 670 张训练图像和 331 张测试图像。本仓库使用的是第三方社区仓库从掩膜导出的 **168 张图像子集**，不是论文全量 1000 张图像，也不是论文完整 331 张测试集，因此结果只用于描述该子集和开展方法演示，不能当作论文全量数字的精确复现。

## 使用边界

- 数据版权归 MinneApple 原作者及原发布方所有，此处保留副本仅用于课程学习、复现分析和可核查引用。
- 如需正式研究或再分发，请以官方数据发布页的许可与使用条款为准。
- 本仓库不包含原始 RGB 图像，仅包含公开边界框坐标副本。
