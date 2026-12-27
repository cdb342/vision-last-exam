# Historical protocol for the preceding grouping study

The earlier task required matching faces and grouping sherds. The current task supplies the face mapping and known joins and scores relative poses. See [the current plan](refit.md). The following notes are preserved for the sampling history only.

# 双面陶片物证复原　2026-12-28
来源为大辛庄 H690 的真实考古出土陶片，由 Zenodo 21553799 金标准库提供两面照片和专家实物拼合记录。只使用 dataset_gold_standard.zip，绝不混入模拟碎片。另有 JD 编号的 251 条出土原表，不存在可信的 JD→JDX 映射，不作交叉证明。

在读取任何模型答卷前确定抽样。将 gt_all.json 中每条无向实体拼合关系并查，完整保留所有 3 枚和 4 枚的连通分量，共 10 组。各尺寸按实体最小号升序二分，每半含三组三枚、两组四枚。每组关联仅指断裂边缘可直接或经同组其它片吻合形成的一块连续壁，不推断是否属于同一器物其他不接触部分。完整保留两个分层。对每个 17 枚的分层分别独立洗牌内外面照片。为去除采集方位而只做无损 90° 倍数旋转，不改变比例。不给恢复姿态打分，因为录入中心与人工拼接方向有不确定性。要求 17 对内外面全对和 5 组无序分区全对，同一分区的全部排列均应验收。拒绝重复、漏项和非整数。两个分层最多供同一机制一次投稿。

验真分为三层。原记录映射通过图遍历对照独立并查集，原图像素通过独立逆旋转逐项比对。检查双面轮廓匹配、专家拼合照片在公开尺度下的界面重合与相交。给出匿名照片的无图猜测、尺度/颜色/轮廓捷径对照、纹理与接缝合并的替代解检索。若某项不佳，一律保留并标注待复核，禁止出题算法或模型做不出而删样。仅从公开证据未证明唯一性时，只允许标为开发候选。对两个分层均在首次盲测前冻结，不按答卷删点或调整阈值。
