# Yawn Bbox 标注错误调查报告

> 调查时间: 2026-04-14
> 调查目的: 验证实时监测中 yawn 类别 bbox 画在眼睛位置的原因

---

## 一、调查方法

1. 提取 `merged_dataset_v2/train` 中所有 yawn (class 6) 标注
2. 按数据来源分组统计 bbox y 坐标分布
3. 随机抽样标注样本，对比图片视觉内容与标注是否一致
4. 对比训练数据与实际部署模型的推理结果

---

## 二、数据来源统计

训练集 `merged_dataset_v2/train` 中 yawn (class 6) 共 941 个样本，来源分布：

| 数据源 | yawn 样本数 | 占总数比例 | 平均 y_center | 标注位置 |
|--------|-------------|------------|---------------|----------|
| drowsiness | 541 | 57.5% | **0.579** | 嘴巴区域 ✅ |
| distracted_drive | 279 | 29.6% | **0.286** | 眼睛/额头区域 ❌ |
| driver_distraction | 121 | 12.9% | 0.424 | 需进一步验证 |

**y_center 含义**: YOLO 归一化坐标中，y=0.5 为图像垂直中心，y<0.4 为上方（眼睛/额头），y>0.5 为下方（嘴巴）。

---

## 三、抽样验证

### 3.1 distracted_drive 数据源（问题样本）

#### 样本 1
- 文件: `distracted_drive_4A5395C1-E014-4040-A159-8DD7DDD955C7_jpeg.rf.1eTFv8Q5l62J5Z1dxGrj.jpg`
- 标签: `6 0.249 0.335 0.195 0.250` → yawn, y_center=0.335 (眼睛位置)
- **视觉验证**: 图片中驾驶员正在**转头看向侧面**，嘴巴紧闭，**没有张嘴打哈欠**。bbox 标注在眼睛/额头区域。
- **结论**: ❌ **错误标注** - 驾驶员并未 yawn，但被标注为 yawn

#### 样本 2
- 文件: `distracted_drive_0E394893-979F-4F21-9104-6F3175575A97_jpeg.rf.xHATTQQmsvnTqucxvbA4.jpg`
- 标签: `6 0.238 0.257 0.195 0.250` → yawn, y_center=0.257 (眼睛位置)
- **视觉验证**: 图片中驾驶员**视线朝右下方**，嘴巴正常，**没有 yawn 动作**
- **结论**: ❌ **错误标注** - 同上

#### 样本 3
- 文件: `distracted_drive_A16F690A-1572-40FA-A599-FF9A23FBD8DF_jpeg.rf.p0hKtz9EqxgD8sRmBDVN.jpg`
- 标签: `6 0.238 0.257 0.195 0.250` → yawn, y_center=0.257
- **视觉验证**: 同样本 2，驾驶员视线向右，**没有 yawn**
- **结论**: ❌ **错误标注**

**distracted_drive 共 279 个 yawn 样本，抽样 3 个全部为错误标注**，且标注 bbox 位于眼睛而非嘴巴。

---

### 3.2 drowsiness 数据源（正确样本）

#### 样本 1
- 文件: `drowsiness_16 (96)_png.rf.u2B8HO56djL7B7xYC4Nl.png`
- 标签: `6 0.520 0.580 0.118 0.158` → yawn, y_center=0.580 (嘴巴区域)
- **视觉验证**: 图片中驾驶员**嘴巴明显张开**，可见张嘴动作，bbox 标注在嘴巴位置
- **结论**: ✅ **正确标注**

#### 样本 2
- 文件: `drowsiness_103 (22)_png.rf.Gva8fSfxhxMEcCmyUJvc.png`
- 标签: `6 0.359 0.599 0.124 0.152` → yawn, y_center=0.599 (嘴巴区域)
- **视觉验证**: 图片中驾驶员**张嘴正在 yawn**，bbox 标注在嘴巴
- **结论**: ✅ **正确标注**

#### 样本 3
- 文件: `drowsiness_41 (23)_png.rf.TZxeWq5ACb3iZ4t0N5Mf.png`
- 标签: `6 0.663 0.555 0.120 0.177` → yawn, y_center=0.555 (嘴巴区域)
- **视觉验证**: 图片中驾驶员**张嘴**，bbox 在嘴巴区域
- **结论**: ✅ **正确标注**

**drowsiness 共 541 个 yawn 样本，抽样 3 个全部为正确标注**。

---

## 四、root Cause 结论

### 4.1 根本原因

**`distracted_drive` 数据源的 yawn 标注严重错误**：

1. 该数据集将 **"Eyes Closed" / "Looking Away" 等非 yawn 行为** 错误标注为 class 11 (Yawning)
2. 标注 bbox 位于**眼睛/额头区域**（y_center ≈ 0.25-0.34），而非 yawn 应有的**嘴巴区域**（y_center ≈ 0.55-0.60）
3. 图片内容显示驾驶员在转头/视线偏移，并非 yawn 动作

### 4.2 数据融合影响

`merge_datasets.py` 在合并时：
- `distracted_drive` 的 class 11 (Yawning) → 映射到 class 6 (yawn)
- **错误标注被原封不动带入了训练数据**

### 4.3 对模型的影响

| 影响 | 说明 |
|------|------|
| 位置学习错误 | 模型学到 yawn bbox 在眼睛位置 |
| 类别混淆 | 模型将"转头/视线偏移"误识别为 yawn |
| 误检率高 | 实际部署时，非 yawn 动作被检测为 yawn |

---

## 五、验证方法（可供第三方复现）

### 步骤 1: 提取样本图片和标签

```python
import os
import random

labels_dir = 'E:/GraduationProject/autodl_upload/merged_dataset_v2/labels/train'
images_dir = 'E:/GraduationProject/autodl_upload/merged_dataset_v2/images/train'

# 找出 distracted_drive 中所有 yawn (class 6) 文件
dd_yawn = []
for fname in os.listdir(labels_dir):
    if 'distracted_drive' not in fname or not fname.endswith('.txt'):
        continue
    with open(os.path.join(labels_dir, fname)) as f:
        for line in f:
            if line.startswith('6 '):
                dd_yawn.append(fname)
                break

# 随机抽取 3 个
random.seed(42)
samples = random.sample(dd_yawn, 3)
for fname in samples:
    print(f"标签: {open(os.path.join(labels_dir, fname)).read().strip()}")
    # 对应图片路径: images/train/<fname.txt去掉后缀>.jpg
```

### 步骤 2: 视觉对比

1. 打开对应图片
2. 对比 bbox 位置与图片内容
3. 验证 yawn bbox 是否在嘴巴区域、且驾驶员是否正在 yawn

### 步骤 3: 统计验证

```python
# 统计各数据源 yawn bbox y_center 分布
# y_center < 0.35 → 眼睛/额头位置（错误）
# y_center > 0.50 → 嘴巴位置（正确）
```

---

## 六、建议修复方案

| 方案 | 操作 | 优缺点 |
|------|------|--------|
| **A. 删除错误数据** | 删除 `distracted_drive` 来源的全部 279 个 yawn 样本，重新训练 | 简单，但减少 29.6% yawn 数据 |
| **B. 重新标注** | 用 LabelImg 逐个重新标注 distracted_drive 的 yawn 图片 | 准确，但耗时 |
| **C. 过滤 + 补充** | 删除错误样本，从其他来源补充 yawn 数据（如 DMD s5） | 平衡，推荐 |

---

## 七、附录

### A. 抽样样本列表

| 序号 | 数据源 | 文件名 | y_center | 视觉验证结果 |
|------|--------|--------|----------|-------------|
| 1 | distracted_drive | `4A5395C1...jpg` | 0.335 | ❌ 转头，非 yawn |
| 2 | distracted_drive | `0E394893...jpg` | 0.257 | ❌ 视线偏移，非 yawn |
| 3 | distracted_drive | `A16F690A...jpg` | 0.257 | ❌ 转头，非 yawn |
| 4 | drowsiness | `drowsiness_16 (96).png` | 0.580 | ✅ 张嘴 yawn |
| 5 | drowsiness | `drowsiness_103 (22).png` | 0.599 | ✅张嘴 yawn |
| 6 | drowsiness | `drowsiness_41 (23).png` | 0.555 | ✅张嘴 yawn |

### B. 数据集信息

- 数据集: `autodl_upload/merged_dataset_v2`
- 训练样本总数: 18,098 对
- yawn (class 6) 总数: 941
- 来源: distracted_drive (279) + drowsiness (541) + driver_distraction (121)

---

*本报告由 Claude Code 基于实际数据分析和图片视觉验证生成*
*调查时间: 2026-04-14*
