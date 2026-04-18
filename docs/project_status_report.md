# 项目完整状态报告

> 生成时间: 2026-04-13
> 审计深度: 全部文件逐一探查

---

## 一、项目结构总览

```
E:/GraduationProject/
├── backend/                          # FastAPI 后端 (13 个 Python 文件)
│   ├── main.py                      # 入口
│   ├── config.py                    # 全局配置
│   ├── requirements.txt             # 依赖
│   ├── dms_records.db              # SQLite 数据库 (0字节, 空壳)
│   ├── best.pt                      # 预训练模型 (6.4MB)
│   ├── yolo26n.pt                   # YOLOv8nano (5.5MB)
│   ├── yolov8_cbam.yaml            # 模型架构 (副本)
│   ├── dms_yolov8_cbam_7class2/    # 训练好的模型
│   │   ├── args.yaml               # 训练参数
│   │   ├── results.csv             # 训练日志
│   │   └── weights/best.pt         # 实际使用的模型 (52MB)
│   ├── core/
│   │   └── yolo_engine.py         # YOLO 单例引擎
│   ├── models/
│   │   ├── database.py            # SQLite 操作
│   │   └── schemas.py            # Pydantic 模型
│   ├── services/
│   │   └── detection_service.py   # DetectionService/StreamService/StatsService
│   ├── api/
│   │   ├── deps.py               # 依赖注入
│   │   └── routes/
│   │       ├── detect.py         # /api/detect 系列
│   │       ├── stream.py         # WebSocket 实时流
│   │       ├── stats.py          # /api/stats 系列
│   │       └── model.py         # /api/model 系列
│   ├── utils/
│   │   └── __init__.py          # 空文件
│   ├── violation_records/         # 违规截图存储
│   └── temp/                     # 临时文件
│
├── frontend/                        # React 前端 (22 个 TS/TSX 文件)
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── index.css
│       ├── pages/
│       │   ├── Login.tsx         # 登录页 (硬编码 admin/123456)
│       │   └── Dashboard.tsx     # 主仪表盘 (510行)
│       ├── components/
│       │   ├── dashboard/
│       │   │   ├── BentoCard.tsx
│       │   │   ├── BentoGrid.tsx
│       │   │   ├── VideoMonitor.tsx   # WebSocket 实时视频
│       │   │   ├── OfflineDetect.tsx  # 图片/视频上传
│       │   │   ├── DataReport.tsx     # 统计图表
│       │   │   ├── ModelTuning.tsx    # 模型参数调整
│       │   │   └── WelcomeScreen.tsx
│       │   └── common/
│       │       ├── Button.tsx
│       │       ├── Input.tsx
│       │       ├── Card.tsx
│       │       ├── Skeleton.tsx
│       │       ├── Drawer.tsx
│       │       └── Dock.tsx
│       ├── services/
│       │   ├── api.ts            # Axios 实例
│       │   ├── detectService.ts
│       │   ├── statsService.ts
│       │   └── modelService.ts
│       ├── hooks/
│       │   └── useVoiceAlert.ts  # 语音告警钩子
│       ├── config/
│       │   └── alertConfig.ts    # ⚠️ 类别名称错误
│       └── types/
│           └── index.ts         # ⚠️ 字段名错误
│
├── datasets/                         # 数据集目录
│   ├── distracted_drive/           # 原始数据集 (8,864 张, 仅 train)
│   ├── driver_distraction/         # 原始数据集 (5,415 张, 仅 train)
│   ├── drowsiness/                # 原始数据集 (3,722 张, 仅 train)
│   ├── driver_behavior/           # 原始数据集 (2,762 张, 仅 train)
│   ├── driver_behaviors_v2/       # 原始数据集 (9,901 张, 仅 train)
│   ├── merged_dataset_v2/          # 合并后数据集 (22,558 对)
│   ├── merge_datasets.py         # 合并脚本
│
├── autodl_upload/                   # AutoDL 训练包
│   ├── setup_cbam.py             # CBAM 注册脚本
│   ├── train_cbam.py             # 训练脚本
│   ├── yolov8_cbam.yaml         # 模型架构
│   └── merged_dataset_v2/        # 训练数据副本 (22,558 对)
│
├── autodl_upload_final.zip        # 3.2GB 最终上传包
│
├── run_exp/                        # 训练实验脚本
│   ├── train_cbam.py
│   ├── train_autodl.py
│   ├── train_autodl_cbam.py
│   └── setup_cbam.py
│
├── scripts/                        # 数据处理脚本
│   ├── parse_vcd_annotations.py  # DMD VCD 标注解析
│   ├── extract_frames.py         # 帧提取
│   ├── extract_drinking_frames.py
│   ├── parse_drinking.py
│   ├── extract_videos.py
│   ├── extract_json.py
│   ├── list_tar.py
│   ├── video_to_images.py
│   ├── train.py
│   └── validators/               # ⚠️ 35 个调试脚本
│       ├── check_dataset.py
│       ├── check_merged.py
│       ├── verify_dataset.py
│       ├── fix_orphans.py
│       ├── clean_invalid_lines.py
│       ├── deep_integrity_check.py
│       └── ... (共 35 个)
│
├── docs/                           # 文档
│   ├── architecture/
│   ├── design/
│   ├── data/
│   └── devlog/
│
├── check_overlap.py               # 标签重叠检查
├── pack_for_autodl.py             # 打包脚本
├── audit_all.py                   # 审计脚本 (17KB)
├── convert_docs.py
├── zip_safe.py
└── CLAUDE.md                      # 项目指南
```

---

## 二、文件统计

| 类别 | 数量 |
|------|------|
| Backend Python 文件 | 13 |
| Frontend TS/TSX 文件 | 22 |
| 调试脚本 (scripts/validators/) | 35 |
| 文档 .md 文件 | 30+ |
| 数据集目录 | 6 |
| 训练脚本副本 | 3 份 (autodl_upload, run_exp, 根目录) |

---

## 三、模型状态

### 3.1 训练结果

```
最终指标 (epoch 100):
  mAP50:      97.4%
  mAP50-95:   71.5%
  Precision:   94.6%
  Recall:      94.2%

训练配置:
  架构: YOLOv8m-CBAM (medium scale)
  Epochs: 100 (patience=50 早停)
  Batch: 16
  Image Size: 640
  优化器: AdamW
  设备: RTX 4090 (AMP 混合精度)
```

### 3.2 模型文件位置

| 文件 | 大小 | 用途 |
|------|------|------|
| `backend/dms_yolov8_cbam_7class2/weights/best.pt` | 52MB | ✅ 当前使用 |
| `backend/best.pt` | 6.4MB | 预训练备用 |
| `backend/yolo26n.pt` | 5.5MB | YOLOv8nano 备用 |

---

## 四、数据集实际状态

### 4.1 autodl_upload/merged_dataset_v2 (训练数据)

| Split | 图片 | 标签 | 状态 |
|-------|------|------|------|
| train | 18,098 | 18,098 | ✅ |
| valid | 2,213 | 2,213 | ✅ |
| test | 2,247 | 2,247 | ✅ |
| **总计** | **22,558** | **22,558** | ✅ 完全匹配 |

### 4.2 7 类定义

| ID | 类别名 | 来源合并 |
|----|--------|----------|
| 0 | `awake` | 清醒状态 |
| 1 | `distracted` | 分心 |
| 2 | `fatigue` | drowsy + head_drop 合并 |
| 3 | `drinking` | 喝水 |
| 4 | `phone` | 打电话 |
| 5 | `smoking` | 吸烟 |
| 6 | `yawn` | 打哈欠 |

---

## 五、API 完整路由

### 5.1 检测接口
- `POST /api/detect` - 单张图片
- `POST /api/detect/batch` - 批量
- `POST /api/detect/video` - 视频
- `GET /api/detect/classes` - 类别列表

### 5.2 统计接口
- `GET /api/stats` - 今日/周/月/总
- `GET /api/stats/daily?days=N` - 每日趋势
- `GET /api/stats/export` - CSV 导出
- `GET /api/violations` - 违规列表
- `GET /api/violations/{id}` - 单条记录
- `DELETE /api/violations/{id}` - 删除
- `POST /api/clear` - 清空

### 5.3 模型管理
- `GET /api/model/config` - 获取配置
- `POST /api/model/config` - 更新配置
- `POST /api/model/reload` - 热重载
- `GET /api/model/info` - 模型信息
- `GET /api/model/health` - 健康检查

### 5.4 实时流
- `WebSocket /api/stream/ws` - 实时检测
- `WebSocket /api/stream/ws/dummy` - 测试端点
- `GET /api/stream/status` - 流状态
- `POST /api/stream/start` - 启动
- `POST /api/stream/stop` - 停止

---

## 六、严重问题汇总

### 🔴 问题 1: 前端 alertConfig.ts 类别名与模型不匹配

```
后端模型返回: fatigue, phone, smoking, distracted, yawn, drinking
前端配置:      drowsy, head drop, phone, yawn, distracted, smoking
```

**影响**: `drowsy` 和 `head drop` 的语音告警永远不会触发，`drinking` 检测后不告警

**修复**: 更新 `frontend/src/config/alertConfig.ts`

---

### 🔴 问题 2: TypeScript 类型字段名不匹配

```typescript
// 前端定义 (错误)
interface DetectionResult {
  class: string;  // ❌
}

// 后端实际返回
{ class_name: "fatigue", confidence: 0.85, bbox: [...] }
```

**修复**: 更新 `frontend/src/types/index.ts` 中 `DetectionResult` 接口

---

### 🔴 问题 3: 硬编码凭证

```typescript
// frontend/src/pages/Login.tsx
const VALID_USERNAME = 'admin'   // 公开显示在登录页
const VALID_PASSWORD = '123456'  // 硬编码密码
```

---

### 🟡 问题 4: 无 .env 文件

`config.py` 配置了 `env_file = ".env"`，但项目根目录无 `.env` 文件也无 `.env.example`。

---

### 🟡 问题 5: 35 个调试脚本待清理

`scripts/validators/` 下的调试脚本是一次性的：
- check_dataset.py, check_dataset2-4.py
- check_merged.py, check_merged2.py, check_merged_mobile.py
- verify_dataset.py, verify_upload.py
- fix_orphans.py, clean_invalid_lines.py
- count_all.py, count_full.py, count_simple.py
- find_missing.py, find_smoking.py
- 等等...

---

### 🟡 问题 6: 重复的脚本副本

| 脚本 | 位置 |
|------|------|
| train_cbam.py | 根目录, run_exp/, autodl_upload/ |
| setup_cbam.py | 根目录, run_exp/, autodl_upload/ |

---

### 🟡 问题 7: 文档与实际不符

`docs/architecture/项目概述.md` 等文档中：
- 提到的 `train.py`, `resume.py`, `predicate.py` 不存在
- 提到的 `drowsiness_data/` 目录不存在
- 违规类别列表已过时

---

### 🟡 问题 8: 数据库文件是空壳

`backend/dms_records.db` 和 `run_exp/dms_records.db` 都是 0 字节，实际数据库在运行后创建。

---

## 七、配置对比

### 7.1 config.py 实际值

```python
model_path = "dms_yolov8_cbam_7class2/weights/best.pt"
default_confidence = 0.55
default_iou = 0.4
violation_classes = ["fatigue", "phone", "smoking", "distracted", "yawn", "drinking"]
```

### 7.2 后端 services/detection_service.py CLASS_COLORS

```python
CLASS_COLORS = {
    'fatigue': (0, 0, 255),      # 红色
    'drinking': (255, 0, 0),      # 蓝色
    'phone': (0, 255, 0),         # 绿色
    'smoking': (128, 0, 128),     # 紫色
    'distracted': (0, 255, 255), # 黄色
    'yawn': (255, 165, 0),        # 橙色
    'awake': (0, 255, 0),         # 绿色
}
```

---

## 八、优先修复清单

| 优先级 | 问题 | 修复位置 |
|--------|------|----------|
| 🔴 高 | 前端类别名错误 | `frontend/src/config/alertConfig.ts` |
| 🔴 高 | TypeScript 字段名错误 | `frontend/src/types/index.ts` |
| 🟡 中 | 硬编码凭证 | `frontend/src/pages/Login.tsx` |
| 🟡 中 | 更新文档 | `docs/architecture/` 下过时文档 |
| 🟡 中 | 清理调试脚本 | 删除 `scripts/validators/` |
| 🟡 中 | 创建 .env.example | 根目录 |
| 🟡 中 | 统一脚本副本 | 保留一份，删除重复 |
| 🟢 低 | 清理空数据库文件 | 删除 0 字节的 db 文件 |

---

## 九、运行指令

### 后端
```bash
conda activate yolov8_cbam
cd E:/GraduationProject/backend
python main.py
# http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 前端
```bash
cd E:/GraduationProject/frontend
npm install
npm run dev
# http://localhost:5173
# 登录: admin / 123456
```

---

*本报告由 Claude Code 全量审计生成*
