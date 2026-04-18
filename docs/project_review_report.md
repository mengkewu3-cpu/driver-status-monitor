# 项目文件审查报告

> 生成时间: 2026-04-13
> 审查范围: `E:/GraduationProject/`
> 最近更新: 添加 exp2 模型追查结果

---

## 一、项目结构概览

```
E:/GraduationProject/
├── backend/              # 后端代码 (FastAPI)
├── frontend/             # 前端代码 (React + TypeScript)
├── docs/                 # 文档目录
├── datasets/             # 数据集目录
├── scripts/              # 训练脚本
├── tests/                # 测试/实验代码
├── run_exp/              # 实验目录
├── openspec/             # 变更管理 (空)
├── autodl_upload/        # 上传准备 (含merged_dataset_v2)
├── .venv/                # Python虚拟环境 (已被.gitignore忽略)
├── CLAUDE.md             # Claude Code指引
├── README.md             # 项目说明
├── .gitignore            # Git忽略配置
├── audit_all.py          # 审计脚本
└── [35个Python临时脚本]   # 待清理
```

---

## 二、Git 版本控制状态

### 2.1 远程仓库
```
origin  https://github.com/mengkewu3-cpu/driver-status-monitor.git
```

### 2.2 提交历史 (3次提交)

| Commit | 日期 | 说明 |
|--------|------|------|
| `3051241` | 2026-04-09 16:49 | fix: 修复模型路径、添加 API 配置、统一依赖 |
| `4e28942` | 2026-04-09 16:32 | chore: 移除 .venv 虚拟环境，添加 .gitignore 规则 |
| `3f9b64a` | 2026-04-09 16:24 | Initial commit: 驾驶员状态监控系统 |

### 2.3 当前状态
- **main 分支**: 最新代码（部分修改未提交）
- **master 分支**: 与 main 相同（历史分支）
- **未提交修改**: 31个文件

---

## 三、exp2 模型追查结果

### 3.1 exp2 模型信息

根据文档记录 (`docs/devlog/模型清单与训练关系_20260404.md`):

| 项目 | 内容 |
|------|------|
| **实验名称** | `driving_final_exp2` |
| **模型路径** | `ultralytics/runs/detect/runs/train/driving_final_exp2/weights/best.pt` |
| **mAP50** | **79.3%** (最佳) |
| **mAP50-95** | 49.8% |
| **Precision** | 81.9% |
| **Recall** | 71.9% |
| **训练配置** | 从 exp2/last.pt 恢复训练，100 epochs |

### 3.2 训练历史关系

```
driving_cbam_exp (旧数据，6类，mAP 14%，失败)
    → 替换数据集（从 driving_data → drowsiness_data，类别从6→7）
driving_final_exp (从零开始训练，中途断，无 results.csv)
    → 新节点恢复训练 (resume=True)
driving_final_exp2 (训练完成，mAP 79.3% ✓ 最优模型)
    → 再次断点恢复训练
driving_final_exp3 (训练完成，mAP 77.8%，smoking 误检率反而下降)
```

### 3.3 exp2 vs exp3 对比

| 指标 | exp2 (最优) | exp3 |
|------|------------|------|
| mAP50 | **79.3%** | 77.8% |
| mAP50-95 | **49.8%** | 46.3% |
| Precision | **81.9%** | 80.5% |
| Recall | 71.9% | **73.1%** |

**结论**: exp3 是过拟合/过训练(over-training)产物，exp2 为最优模型

### 3.4 exp2 模型现状

| 存储位置 | 状态 |
|----------|------|
| `ultralytics/runs/train/driving_final_exp2/weights/best.pt` | **不存在** (已删除) |
| Git 跟踪 | **未跟踪** (.pt 在 .gitignore 中) |
| 远程 GitHub | **无** (大文件未上传) |

**结论**: exp2 模型文件**已丢失，无法通过 Git 恢复**

### 3.5 exp2 可能的备份位置

1. **AutoDL 云端**: 如果之前上传到 AutoDL 训练，模型可能还在云端存储
2. **本地其他位置**: 检查是否有 external HDD、云盘等
3. **重新训练**: 使用 `autodl_upload/` 中的配置和数据重新训练

---

## 四、当前可用模型

| 模型路径 | 大小 | 说明 |
|----------|------|------|
| `backend/best.pt` | 6.4MB | 当前部署模型 |
| `backend/yolo26n.pt` | 5.5MB | YOLOv8n 原始模型 |
| `backend/dms_yolov8_cbam_7class2/weights/best.pt` | - | AutoDL 训练结果 |

---

## 五、数据集问题（详见 dataset_review_report.md）

### 5.1 主要数据集

| 数据集 | train图片 | train标签 | 问题 | 状态 |
|--------|-----------|-----------|------|------|
| **balanced_dataset** | 30,739 | 24,598 | 6,141张图片无标签 | 需修复 |
| **merged_dataset_v2** | 15,167 | 18,098 | 2,931个标签无对应图片 | 需修复 |
| distracted_drive | 8,864 | 8,864 | 类别不连续(1,3,4,7-11) | 原始数据 |
| driver_distraction | 5,415 | 5,415 | 正常 | 原始数据 |
| drowsiness | 3,722 | 3,722 | 正常 | 原始数据 |
| driver_behavior | 2,762 | 2,762 | 待检查 | 原始数据 |
| driver_behaviors_v2 | 9,901 | 9,901 | 类别不连续 | 原始数据 |

### 5.2 空目录

| 目录 | 问题 |
|------|------|
| `datasets/merged_dataset/` | 完全为空 |
| `datasets/merged_dataset_test/` | 完全为空 |
| `datasets/cloud_training_data/` | 0字节 |
| `datasets/__pycache__/` | Python缓存 |

---

## 六、临时脚本清理建议

### 6.1 临时检查脚本（34个）

| 类别 | 数量 | 建议 |
|------|------|------|
| check_* | 21 | 删除 |
| count_* | 3 | 删除 |
| find_* | 2 | 删除 |
| verify_* | 3 | 删除 |
| fix_* | 1 | 删除 |
| quick_* | 1 | 删除 |
| convert_*, pack_*, zip_* | 3 | 删除 |

### 6.2 根目录临时文件

| 文件 | 大小 | 建议 |
|------|------|------|
| yawn_anno.jpg | 83KB | 删除 |
| yawn鏍囨淳.jpg | 84KB | 删除（重复） |
| verify_upload.py | - | 删除 |
| audit_all.py | 17KB | **保留** |

### 6.3 重复文件

| 文件 | 位置 | 建议 |
|------|------|------|
| yolov8_cbam.yaml | scripts/ | 删除，保留 backend/ |
| setup_cbam.py | tests/ | 删除，保留 scripts/ |
| train_cbam.py | tests/ | 删除，保留 scripts/ |

---

## 七、.gitignore 配置问题

### 当前问题
```gitignore
# datasets/ 会忽略整个数据集目录
datasets/

# 但以下大文件未被忽略
autodl_upload_final.zip  # 3.1GB 未被忽略
```

### 建议修改
```gitignore
# 修改 datasets/ 为更精细的控制
datasets/*.zip

# 添加
autodl_upload_final.zip
*.jpg  # 临时测试图片
```

---

## 八、文件大小汇总

| 类别 | 大小 | 说明 |
|------|------|------|
| autodl_upload_final.zip | 3.1GB | 压缩备份，未被忽略 |
| datasets/balanced_dataset | ~3.6GB | 已忽略 ✓ |
| backend/best.pt | 6.4MB | 未被忽略 |
| backend/yolo26n.pt | 5.5MB | 未被忽略 |
| frontend/node_modules | 较大 | 已忽略 ✓ |

---

## 九、建议删除清单

### 立即删除（安全删除）

#### 空目录 (7个)
```
datasets/merged_dataset/
datasets/merged_dataset_test/
datasets/cloud_training_data/
datasets/__pycache__/
openspec/specs/
openspec/changes/archive/
autodl_upload/merged_dataset_v2/
```

#### 临时脚本 (34个)
```
check_all_ds.py, check_dataset.py, check_dataset2.py, check_dataset3.py,
check_dataset4.py, check_drowsiness_labels.py, check_merged.py,
check_merged_mobile.py, check_merged2.py, check_mobile.py,
check_mobile_all.py, check_mobile_mapping.py, check_mobile_simple.py,
check_model.py, check_old_dataset.py, check_pair.py, check_source.py,
check_source_v2.py, check_source2.py, check_src_drowsiness.py,
check_summary.py, count_all.py, count_full.py, count_simple.py,
find_missing.py, find_smoking.py, fix_orphans.py, quick_check.py,
convert_docs.py, pack_for_autodl.py, verify_dataset.py, verify_mobile.py,
verify_upload.py, zip_safe.py
```

#### 重复文件 (4个)
```
scripts/yolov8_cbam.yaml
tests/setup_cbam.py
tests/train_cbam.py
yawn_anno.jpg
yawn鏍囨淳.jpg
```

### 考虑删除

| 文件 | 大小 | 原因 |
|------|------|------|
| autodl_upload_final.zip | 3.1GB | 冗余备份 |
| tests/dms_records.db | 0字节 | 空数据库 |
| tests/train_autodl.py | 3.3KB | 与 scripts/train_cbam.py 重复 |

---

## 十、保留文件

| 文件/目录 | 说明 |
|-----------|------|
| CLAUDE.md | Claude Code 项目指引 |
| README.md | 项目说明文档 |
| .gitignore | Git 配置 |
| audit_all.py | 项目审计脚本 |
| backend/ | 后端完整代码 |
| frontend/ | 前端完整代码 |
| docs/ | 完整文档目录 |
| scripts/ | 训练脚本（去重后保留） |
| autodl_upload/ | 云端训练配置（需验证是否完整） |
| datasets/ | 数据集（需修复） |
| run_exp/ | 实验目录 |

---

## 十一、项目文档清单

### 11.1 架构文档 (docs/architecture/)

| 文档 | 说明 |
|------|------|
| API接口.md | API 设计文档 |
| YOLOv8_CBAM技术报告.md | 模型技术细节 |
| 部署指南.md | 部署说明 |
| 后端架构.md | 后端架构设计 |
| 前端架构.md | 前端架构设计 |
| 项目分析报告.md | 项目分析 |
| 项目概述.md | 项目概览 |

### 11.2 数据文档 (docs/data/)

| 文档 | 说明 |
|------|------|
| 数据处理脚本.md | 数据处理说明 |
| 数据集说明.md | 数据集说明 |

### 11.3 设计文档 (docs/design/)

多个设计方案文档

### 11.4 开发日志 (docs/devlog/)

| 文档 | 日期 | 说明 |
|------|------|------|
| 模型清单与训练关系_20260404.md | 2026-04-04 | **重要**: exp2/exp3 模型对比 |
| AutoDL训练问题报告_20260410.md | 2026-04-10 | 训练问题分析 |
| 数据集处理记录_20260411.md | 2026-04-11 | 数据集修复记录 |
| 模型检测问题诊断与修复_20260412.md | 2026-04-12 | 模型问题诊断 |

---

## 十二、清理后的项目结构

```
E:/GraduationProject/
├── backend/              # 后端代码
│   ├── api/             # API 路由
│   ├── core/            # 核心模块 (YOLO引擎)
│   ├── models/          # 数据模型
│   ├── services/        # 服务层
│   ├── config.py        # 配置文件
│   ├── main.py          # 入口
│   ├── best.pt          # 当前模型
│   ├── yolo26n.pt       # 原始模型
│   └── dms_yolov8_cbam_7class2/  # 训练输出
├── frontend/            # 前端代码
│   └── src/             # React 源码
├── docs/                # 文档目录
│   ├── architecture/    # 架构文档
│   ├── data/           # 数据文档
│   ├── design/          # 设计文档
│   ├── devlog/         # 开发日志
│   └── diagrams/        # 图表
├── datasets/            # 数据集（需修复）
├── scripts/             # 训练脚本（精简后）
├── tests/               # 测试代码（精简后）
├── run_exp/             # 实验目录
├── .venv/               # Python虚拟环境
├── CLAUDE.md            # Claude Code指引
├── README.md            # 项目说明
├── .gitignore           # Git忽略配置
└── audit_all.py         # 审计脚本
```

---

*本报告由 Claude Code 自动生成*
*生成时间: 2026-04-13*
