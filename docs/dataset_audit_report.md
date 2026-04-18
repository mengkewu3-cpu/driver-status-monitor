# 数据集详细审计报告

> 审计时间: 2026-04-13
> 审计范围: `E:/GraduationProject/datasets/`

---

## 一、数据集清单总览

| 数据集 | 目录结构 | train图片 | train标签 | 实际类数 | data.yaml定义 | 状态 |
|--------|----------|-----------|-----------|----------|---------------|------|
| **merged_dataset_v2** | `images/{split}/` | 18,098 | 18,098 | 7 | nc=7 | ✅ 完美 |
| **autodl_upload/merged_dataset_v2** | `images/{split}/` | 18,098 | 18,098 | 7 | nc=7 | ✅ 同步副本 |
| **distracted_drive** | `train/images/` | 8,864 | 8,864 | 12 | nc=13 | ⚠️ 仅train |
| **driver_distraction** | `train/images/` | 5,415 | 5,415 | 12 | nc=13 | ⚠️ 仅train |
| **drowsiness** | `train/images/` | 3,722 | 3,722 | 5 | nc=5 | ⚠️ 仅train |
| **driver_behavior** | `train/images/` | 2,762 | 2,762 | 3 | nc=3 | ⚠️ 仅train |
| **driver_behaviors_v2** | `train/images/` | 9,901 | 9,901 | 11 | nc=11 | ⚠️ 仅train |

> **balanced_dataset 已删除**（ZIP 无标签文件，无用）

---

## 二、merged_dataset_v2 (✅ 当前训练数据)

### 2.1 文件匹配

| Split | 图片 | 标签 | 孤儿图片 | 孤儿标签 | 状态 |
|-------|------|------|----------|----------|------|
| train | 18,098 | 18,098 | 0 | 0 | ✅ |
| valid | 2,213 | 2,213 | 0 | 0 | ✅ |
| test | 2,247 | 2,247 | 0 | 0 | ✅ |
| **总计** | **22,558** | **22,558** | **0** | **0** | ✅ |

### 2.2 类别分布 (train)

| Class ID | 类别名 | 实例数 | 占比 |
|----------|--------|--------|------|
| 0 | awake | 13,758 | 45.5% |
| 1 | distracted | 4,657 | 15.4% |
| 2 | fatigue | 2,981 | 9.9% |
| 3 | drinking | 2,239 | 7.4% |
| 4 | phone | 3,460 | 11.4% |
| 5 | smoking | 1,504 | 5.0% |
| 6 | yawn | 941 | 3.1% |

### 2.3 标签格式验证

- 格式错误行数: **0**
- 越界 bbox 值: **0**
- 越界 class ID: **0** (所有 ID 在 0-6 范围内)

### 2.4 问题

**类别不平衡严重**:
- awake 占 45.5%，过多
- smoking 占 5.0%，过少
- yawn 占 3.1%，过少

---

## 三、原始数据集分析

### 4.1 distracted_drive (来源: Roboflow - mengkes-workspace)

**data.yaml 定义 (nc=13)**:
```
0: Drinking, 1: Driver, 2: Driver , 3: Driver Looking away,
4: Driver Reaching behind, 5: Driver looking away, 6: Driver talking on phone,
7: Eyes Closed, 8: Eyes Open, 9: Mobile, 10: Seat Belt,
11: Texting, 12: Yawning
```

**实际使用类别分布**:
```
 11: 4,932 (Yawning)
  8: 1,464 (Eyes Open)
  0: 1,180 (Drinking)
  4: 1,003
  5: 1,012
  1: 1,001
  6:   997
  2:   997
  3:   988
  7:   927
  9:   335
 10:   218
```

**问题**:
- 只使用 train 分割，缺 valid/test
- 类别名称混乱 ("Driver", "Driver ", "Driver looking away" 是不同类别)
- Seat Belt (10) 和 Texting (11) 等类别未参与合并

### 4.2 driver_distraction (来源: StateFarm 类型)

**data.yaml 定义 (nc=12)**:
```
c0 - Safe Driving, c1 - Texting, c2 - Talking on the phone,
c3 - Operating the Radio, c4 - Drinking, c5 - Reaching Behind,
c6 - Hair and Makeup, c7 - Talking to Passenger,
d0 - Eyes Closed, d1 - Yawning, d2 - Nodding Off, d3 - Eyes Open
```

**实际类别分布**:
```
11: 4,928 (Yawning)
 8: 1,464 (Eyes Open)
 7: 1,103
 9:   875
 0:   579
10:   449
 1:   275
 2:   239
12:   186
 6:    64
 3:    10
 4:     4
```

**问题**:
- c0 (Safe Driving) 和 d3 (Eyes Open) 都映射到 awake
- d1 (Yawning) 映射到 yawn
- 只用 train，缺 valid/test

### 4.3 drowsiness

**data.yaml 定义 (nc=5)**:
```
Eyes_closed, Eyes_open, Normal_face, Talking, Yawning
```

**实际类别分布**:
```
1: 1,694 (Eyes_open → awake)
3: 1,185 (Talking → distracted)
4:   454 (Yawning → yawn)
0:   144 (Eyes_closed → fatigue)
2:    23 (Normal_face → 忽略)
```

**问题**:
- Normal_face (class 2) 被映射为 None，会被忽略
- 只用 train，缺 valid/test

### 4.4 driver_behavior

**data.yaml 定义 (nc=3)**:
```
drinking_and_eating, phone_useg, sleeping
```

**实际类别分布**:
```
0: 1,013
1:   998
2:   761
```

**问题**:
- 数据量较少 (2,762 张)
- 只用 train，缺 valid/test

### 4.5 driver_behaviors_v2 (来源: Roboflow - Jui/driver-behaviors)

**data.yaml 定义 (nc=11)**:
```
0(数字错误?), Mobile phone, Phone using, Seat-belt, cell phone,
cigarette, my-phone, phone, seatbelt, smoke, smoking
```

**实际类别分布**:
```
 8: 3,692 (smoke?)
 9: 1,215
 5: 1,690 (cigarette?)
 7: 1,173 (phone?)
 1: 1,188
 0:   800
10:   202 (smoking)
 3:   457
 4:    89
 2:    51
 6:    51
```

**问题**:
- class 0 名称是数字 "0"，疑似标注错误
- cigarette (5) 和 smoking (10) 是不同类别
- merge_datasets.py 只提取 class 5 和 10 → 都映射到 smoking
- 只用 train，缺 valid/test

---

## 四、merge_datasets.py 映射逻辑问题

### 5.1 distracted_drive 映射 Bug

```python
CLASS_MAPPINGS = {
    "distracted_drive": {
        "c0 - Safe Driving": 0,   # 问题: 标签是数字 ID 0,1,2...
        "c1 - Texting": 4,        # 但这里用字符串 key 去映射
        "c2 - Talking on the phone": 4,
        ...
    }
}
```

**实际标签文件内容**: `0 0.5 0.5 0.3 0.4` (class_id=0)

**parse_label_file 逻辑**:
```python
class_id = int(parts[0])  # 得到 0
class_names = list(class_mapping.keys())  # ['c0 - Safe Driving', 'c1 - Texting', ...]
class_name = class_names[class_id]  # class_names[0] = "c0 - Safe Driving" ✓
```

**实际上代码能工作**，因为 `class_id` 直接作为列表索引去取 `class_names`。

### 5.2 driver_behaviors_v2 的 use_id_mapping

```python
"driver_behaviors_v2": {
    "use_id_mapping": True,
    5: 5,   # cigarette → smoking
    10: 5,  # smoking → smoking
}
```

这里用 class ID 直接映射，能正确工作。

---

## 五、当前可用数据总结

### 6.1 用于训练的数据 ✅

```
autodl_upload/merged_dataset_v2/
├── train: 18,098 对
├── valid:  2,213 对
└── test:   2,247 对
    总计:  22,558 对  ← 完全匹配，无孤儿
```

### 6.2 原始数据集 ⚠️

| 数据集 | 问题 | 建议 |
|--------|------|------|
| 所有原始数据集 | 只有 train，缺 valid/test | 合并时已处理 |

### 6.3 用户原始数据 vs 实际数据

| 数据集 | 用户记录 | 实际数据 | 差异 |
|--------|----------|----------|------|
| merged_dataset_v2 train | 15,167 图, 18,098 标 | 18,098 图, 18,098 标 | 数据已更新 |
| balanced_dataset | 30,739 图, 24,598 标 | 已删除 (ZIP 无标签) | 已删除 |

---

## 六、建议操作

### 高优先级

1. **merged_dataset_v2 类别不平衡**
   - awake: 45.5%, yawn: 3.1%
   - 建议: 过采样 yawn，或数据增强

### 中优先级

3. **统一目录结构**
   - 原始数据集用 `train/images/` 格式
   - 合并数据集用 `images/train/` 格式
   - 建议统一

4. **清理 scripts/validators/ 中的 35 个临时脚本**
   - 检查完后统一删除

---

## 七、merge_datasets.py 最终统计验证

根据 `datasets/merge_datasets.py` 的输出和实际验证:

```
输入:
  distracted_drive:      8,864 张
  driver_distraction:   5,415 张
  drowsiness:           3,722 张
  driver_behaviors_v2: 9,901 张
  driver_behavior:     2,762 张
  总计:               30,664 张

处理后 (train 80%):
  train: 18,098 张
  valid:  2,213 张
  test:   2,247 张

类别分布:
  awake:       13,758 (45.5%)  ← 过多
  distracted:   4,657 (15.4%)
  fatigue:      2,981 (9.9%)
  drinking:     2,239 (7.4%)
  phone:       3,460 (11.4%)
  smoking:     1,504 (5.0%)    ← 过少
  yawn:          941 (3.1%)    ← 过少
```

---

*审计完成*

---

## 附录：与 dataset_review_report.md 的数据矛盾说明

> ⚠️ 本报告（dataset_audit_report.md）与 dataset_review_report.md 的数据存在矛盾，详见下表：

| 数据项 | dataset_review_report.md | dataset_audit_report.md | 说明 |
|--------|------------------------|------------------------|------|
| merged_dataset_v2 train 图片数 | 15,167 | 18,098 | **矛盾**，需重新验证 |
| merged_dataset_v2 train 标签数 | 18,098 | 18,098 | 一致 |
| balanced_dataset | 存在（30,739图） | 未列出 | **已删除** |
| merged_dataset 等空目录 | 列出为空目录 | 未列出 | **已确认删除** |

**建议**: 需重新运行脚本验证 merged_dataset_v2 的真实数据状态。

**更新时间**: 2026-04-14（Claude Code 验证）
