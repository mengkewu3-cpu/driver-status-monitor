# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

**驾驶员状态监控系统** - 基于 YOLOv8-CBAM 的驾驶员状态实时检测系统，用于检测疲劳驾驶（打哈欠、闭眼）、分心行为（打电话、抽烟、喝水）等违规行为。使用 DMD（Driver Monitoring Dataset）数据集进行研究。

## 技术栈

| 层级 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI + Uvicorn |
| 深度学习 | Ultralytics YOLOv8 + CBAM 注意力模块 |
| 数据库 | SQLite (dms_records.db) |
| 前端框架 | React 18 + TypeScript + Vite |
| 样式方案 | Tailwind CSS + Framer Motion |
| 实时通信 | WebSocket |

## 运行命令

### 后端 (backend/)

**必须使用 conda 环境 `yolov8_cbam`（包含 PyTorch 2.7.1+cu118）**

```bash
conda activate yolov8_cbam
cd E:/GraduationProject/backend
python main.py                    # 启动 FastAPI 服务 (http://localhost:8000)
uvicorn main:app --reload         # 开发模式热重载
```

### 前端 (frontend/)

```bash
cd E:/GraduationProject/frontend
npm install                       # 安装依赖
npm run dev                       # 启动 Vite 开发服务器 (http://localhost:5173)
npm run build                     # 生产构建
```

## 架构说明

### 后端目录结构 (backend/)

```
backend/
├── main.py              # FastAPI 入口
├── config.py            # 全局配置（违规类别、模型路径、阈值等）
├── core/
│   └── yolo_engine.py   # YOLO 单例引擎（模型加载与推理）
├── models/
│   ├── database.py      # SQLite 数据库操作（violations、detections 表）
│   └── schemas.py       # Pydantic 数据模型
├── services/
│   └── detection_service.py  # 检测服务层（Detection/Stream/Stats）
└── api/routes/
    ├── detect.py        # POST /api/detect, /api/detect/batch 离线检测
    ├── stream.py        # WebSocket /api/stream/ws 实时流
    ├── stats.py         # GET /api/stats, /api/violations, /api/summary 统计
    └── model.py         # GET/POST /api/model/config, /api/model/reload 模型管理
```

### 前端目录结构 (frontend/src/)

```
frontend/src/
├── App.tsx              # 根组件
├── pages/
│   └── Dashboard.tsx     # 主仪表盘页面（BentoGrid 布局）
├── components/
│   ├── dashboard/
│   │   ├── VideoMonitor.tsx   # WebSocket 实时视频监控
│   │   ├── OfflineDetect.tsx  # 图片上传离线检测
│   │   ├── DataReport.tsx     # 违规统计数据
│   │   └── ModelTuning.tsx    # 模型参数调整
│   └── common/          # 通用 UI 组件
├── services/            # API 客户端服务
├── config/alertConfig.ts # 语音告警配置
└── types/index.ts       # TypeScript 类型定义
```

## 关键配置

### 7 类模型 (backend/config.py)

```python
# 模型返回的 7 个类别
model_classes = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]

# 违规告警类别（不在此列表中的类别不触发语音告警）
violation_classes = ["fatigue", "phone", "smoking", "distracted", "yawn", "drinking"]
# 注意: awake 是正常状态不告警
```

### 当前使用模型
- 模型路径：`backend/dms_yolov8_cbam_7class2/weights/best.pt`（52MB）
- 训练指标：mAP50=97.4%, mAP50-95=71.5%
- 输入尺寸：640×640
- 架构：YOLOv8m-CBAM

### 检测阈值
- 默认置信度：0.55（config.py 中 `default_confidence`）
- 默认 IoU：0.4（config.py 中 `default_iou`）

### 数据库
- 路径：`backend/dms_records.db`
- 表：`violations` (id, timestamp, action, image_path, confidence, source)、`detections`

## 数据集

### 训练数据集 (autodl_upload/merged_dataset_v2/)
- 总计：22,558 对（train/valid/test = 18,098/2,213/2,247）
- 7 类：awake, distracted, fatigue, drinking, phone, smoking, yawn
- 来源：distracted_drive + driver_distraction + drowsiness + driver_behaviors_v2

### 数据目录
- `datasets/` - 各原始数据集
- `violation_records/` - 检测到的违规截图存储

## 端口分配

| 服务 | 端口 |
|------|------|
| FastAPI 后端 | 8000 |
| Vite 前端 | 5173 |

## API 文档

交互式 API 文档：http://localhost:8000/docs

主要端点：
- `POST /api/detect` - 单张图片检测
- `POST /api/detect/batch` - 批量图片检测
- `POST /api/detect/video` - 视频检测
- `GET /api/stats` - 违规统计数据
- `GET /api/violations` - 违规记录列表
- `GET /api/summary` - 按类型统计
- `WebSocket /api/stream/ws` - 实时视频流检测
- `POST /api/model/reload` - 热重载 YOLO 模型

## 已知问题

### 前端-后端类别名称不一致（需修复）
前端 `alertConfig.ts` 中的类别名称与模型实际返回的不一致：
- 前端使用：`drowsy`, `head drop`
- 模型返回：`fatigue`（drowsy 和 head_drop 合并后的类别）
- 前端缺少：`drinking`

### 临时脚本清理
根目录和 `scripts/validators/` 下有大量调试脚本待清理。
