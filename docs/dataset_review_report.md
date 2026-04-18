# 数据集状态审查报告

> 生成时间: 2026-04-13
> 审查范围: `E:/GraduationProject/datasets/`

---

## 一、数据集清单

### 1. 主数据集

| 数据集 | 路径 | 状态 |
|--------|------|------|
| balanced_dataset | datasets/balanced_dataset | **❌ 已删除** |
| merged_dataset_v2 | datasets/merged_dataset_v2 | ✅ 存在 |
| merged_dataset | datasets/merged_dataset | **❌ 已删除** |
| merged_dataset_test | datasets/merged_dataset_test | **❌ 已删除** |
| cloud_training_data | datasets/cloud_training_data | **❌ 已删除** |

### 2. 子数据集 (原始数据，合并来源)

| 数据集 | 路径 | 类别定义 | 实际类别 | 状态 |
|--------|------|----------|----------|------|
| distracted_drive | datasets/distracted_drive | 12类(0-11) | 1,3,4,7,8,9,10,11 | **类别不连续**，但**目录仍存在** |
| driver_distraction | datasets/driver_distraction | 13类(0-12) | 0-12全覆盖 | 正常 ✅ |
| drowsiness | datasets/drowsiness | 5类(0-4) | 0-4全覆盖 | 正常 ✅ |
| driver_behavior | datasets/driver_behavior | 3类 | - | 待检查 |
| driver_behaviors_v2 | datasets/driver_behaviors_v2 | 11类(0-10) | 0,1,3,5,7,8,9,10 | **类别不连续**，但**目录仍存在** |

### 3. 空目录/无效数据集

> 以下目录已确认删除：
> - merged_dataset ❌
> - merged_dataset_test ❌
> - cloud_training_data ❌
> - balanced_dataset ❌

---

## 二、详细问题列表

### 问题 1: balanced_dataset - 已删除

**状态**: ❌ 该数据集已被删除，无需处理。

---

### 问题 2: merged_dataset_v2 - 需重新验证

**历史记录**: 之前报告指出 train 存在 15,167 图 / 18,098 标的差异。

**最新状态**: 根据 `dataset_audit_report.md`（审计时间: 2026-04-13），merged_dataset_v2 统计如下：

| Split | 图片 | 标签 | 孤儿图片 | 孤儿标签 | 状态 |
|-------|------|------|----------|----------|------|
| train | 18,098 | 18,098 | 0 | 0 | ✅ |
| valid | 2,213 | 2,213 | 0 | 0 | ✅ |
| test | 2,247 | 2,247 | 0 | 0 | ✅ |

> **注意**: 两份报告数字存在矛盾，dataset_audit_report 显示完美匹配，之前的 dataset_review_report 显示不匹配。需人工抽检验证。

---

### 问题 3: 子数据集类别定义问题

#### distracted_drive
- **data.yaml定义**: 12类 (c0-c11)
- **实际使用**: 类别 1,3,4,7,8,9,10,11 (缺少 0,2,5,6)
- **影响**: 训练时类别索引会错位，需重新映射

#### driver_behaviors_v2
- **data.yaml定义**: 11类 (0-10)
- **实际使用**: 类别 0,1,3,5,7,8,9,10 (缺少 2,4,6)
- **影响**: 同上

#### driver_distraction
- **data.yaml定义**: 13类 (0-12)
- **实际使用**: 0-12全覆盖 ✓
- **但**: 类别名称混乱，如 "Driver", "Driver ", "Driver Looking away" 是不同类别

---

### 问题 4: 空/无效数据集目录

> ✅ 以下目录已确认删除：
> - datasets/merged_dataset/ ❌
> - datasets/merged_dataset_test/ ❌
> - datasets/cloud_training_data/ ❌
>
> `datasets/__pycache__/` 如存在可手动删除。

---

### 问题 5: 临时检查脚本冗余

根目录下存在大量临时检查脚本（共30个），建议清理：

```
check_all_ds.py
check_dataset.py
check_dataset2.py
check_dataset3.py
check_dataset4.py
check_drowsiness_labels.py
check_merged.py
check_merged_mobile.py
check_merged2.py
check_mobile.py
check_mobile_all.py
check_mobile_mapping.py
check_mobile_simple.py
check_model.py
check_old_dataset.py
check_pair.py
check_source.py
check_source_v2.py
check_source2.py
check_src_drowsiness.py
check_summary.py
count_all.py
count_full.py
count_simple.py
find_missing.py
find_smoking.py
fix_orphans.py
quick_check.py
verify_dataset.py
verify_mobile.py
verify_upload.py
```

---

### 问题 6: balanced_dataset 类别不平衡

**状态**: ❌ balanced_dataset 已删除，此问题已不存在。

**注**: merged_dataset_v2 的类别不平衡问题仍存在（awake 45.5%, yawn 3.1%, smoking 5.0%），详见 `dataset_audit_report.md` 第2.2节。

---

## 三、建议删除的文件清单

### A. 空目录

> ✅ 已全部删除，无需处理。

### B. 无标签的图片文件

> ❌ balanced_dataset 已删除，无需处理。

### C. 无对应图片的标签文件

> ⚠️ merged_dataset_v2 的标签问题需重新验证。详见"问题 2"备注。

### D. 临时检查脚本（30个）

```
check_all_ds.py
check_dataset.py
check_dataset2.py
check_dataset3.py
check_dataset4.py
check_drowsiness_labels.py
check_merged.py
check_merged_mobile.py
check_merged2.py
check_mobile.py
check_mobile_all.py
check_mobile_mapping.py
check_mobile_simple.py
check_model.py
check_old_dataset.py
check_pair.py
check_source.py
check_source_v2.py
check_source2.py
check_src_drowsiness.py
check_summary.py
count_all.py
count_full.py
count_simple.py
find_missing.py
find_smoking.py
fix_orphans.py
quick_check.py
verify_dataset.py
verify_mobile.py
verify_upload.py
```

---

## 四、建议操作

### 高优先级

1. ✅ **空目录已删除**: merged_dataset, merged_dataset_test, cloud_training_data, balanced_dataset
2. **清理临时脚本**: 删除根目录下的30个check_/verify_/find_/fix_/count_脚本

### 中优先级

3. ❌ **balanced_dataset 已删除**: 无需处理
4. **验证 merged_dataset_v2**: 重新运行脚本确认图片-标签匹配情况（两份报告存在矛盾）

### 低优先级

5. **重新映射子数据集类别**: distracted_drive, driver_behaviors_v2 的类别需要重新映射才能正确合并
6. **人工抽检**: 从 merged_dataset_v2 随机抽取 50-100 张图片，验证标注质量

---

## 五、保留的数据集

经过审查，建议保留以下数据集：

| 数据集 | 路径 | 用途 |
|--------|------|------|
| merged_dataset_v2 | datasets/merged_dataset_v2 | ✅ 当前训练数据集 |
| distracted_drive | datasets/distracted_drive | 原始参考数据 |
| driver_distraction | datasets/driver_distraction | 原始参考数据 |
| drowsiness | datasets/drowsiness | 原始参考数据 |
| driver_behavior | datasets/driver_behavior | 原始参考数据 |
| driver_behaviors_v2 | datasets/driver_behaviors_v2 | 原始参考数据 |

---

*本报告由 Claude Code 更新（验证时间: 2026-04-14）*
- 验证结果：distracted_drive 等数据集目录仍存在
- balanced_dataset、merged_dataset、merged_dataset_test、cloud_training_data 已确认删除
- merged_dataset_v2 数据矛盾待验证
