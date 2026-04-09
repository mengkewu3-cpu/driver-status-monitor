# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

**驾驶员状态监控系�?* - 基于 YOLOv8-CBAM 的驾驶员状态实时检测系统，用于检测疲劳驾驶（打哈欠、闭眼、微睡眠）、分心行为（打电话、抽烟、低头）等违规行为。使�?DMD（Driver Monitoring Dataset）数据集进行研究�?

## 技术栈

| 层级 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI + Uvicorn |
| 深度学习 | Ultralytics YOLOv8 |
| 数据�?| SQLite (dms_records.db) |
| 前端框架 | React 18 + TypeScript + Vite |
| 样式方案 | Tailwind CSS + Framer Motion |
| 实时通信 | WebSocket |

## 运行命令

### 后端 (backend/)

**必须使用 conda 环境 `yolov8_cbam`（包�?PyTorch 2.7.1+cu118�?*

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
├── config.py            # 全局配置（违规类别、模型路径、阈值等�?
├── core/
�?  └── yolo_engine.py   # YOLO 单例引擎（模型加载与推理�?
├── models/
�?  ├── database.py      # SQLite 数据库操作（violations、detections 表）
�?  └── schemas.py      # Pydantic 数据模型
├── services/
�?  └── detection_service.py  # 检测服务层（Detection/Stream/Stats�?
└── api/routes/
    ├── detect.py        # POST /api/detect, /api/detect/batch 离线检�?
    ├── stream.py        # WebSocket /api/stream/ws 实时�?
    ├── stats.py         # GET /api/stats, /api/violations, /api/summary 统计
    └── model.py         # GET/POST /api/model/config, /api/model/reload 模型管理
```

### 前端目录结构 (frontend/src/)

```
frontend/src/
├── App.tsx              # 根组�?
├── pages/
�?  └── Dashboard.tsx     # 主仪表盘页面（BentoGrid 布局�?
├── components/
�?  ├── dashboard/
�?  �?  ├── VideoMonitor.tsx   # WebSocket 实时视频�?
�?  �?  ├── OfflineDetect.tsx  # 图片上传离线检�?
�?  �?  └── DataReport.tsx     # 违规统计数据
�?  └── common/          # 通用 UI 组件
└── services/            # API 客户端服�?
```

## 关键配置

### 违规检测类�?(config.py)
```python
violation_classes = ["drowsy", "head drop", "phone", "smoking", "distracted", "yawn"]
```

### 默认模型
- 模型路径：`backend/yolo26n.pt` �?`config.py` 中配置的路径
- 默认置信度：0.25，IoU�?.5

### 数据�?
- 路径：`backend/dms_records.db`
- 表：`violations` (id, timestamp, action, image_path, confidence)、`detections`

## 数据处理脚本

### VCDjiexi.py
解析 DMD 数据集的 VCD（ASAM OpenLABEL 格式）JSON 标注文件，提�?yawn、drowsy、head_drop、phone、distracted 等动作的目标帧�?

### chouzhen.py
根据标注文件�?DMD 视频中抽取关键帧，依�?`VCDjiexi.py` 输出�?`target_frames.json`�?

## 端口分配

| 服务 | 端口 |
|------|------|
| FastAPI 后端 | 8000 |
| Vite 前端 | 5173 |

## API 文档

交互�?API 文档：http://localhost:8000/docs

主要端点�?
- `POST /api/detect` - 单张图片检�?
- `POST /api/detect/batch` - 批量图片检�?
- `GET /api/stats` - 违规统计数据
- `WebSocket /api/stream/ws` - 实时视频流检�?
- `POST /api/model/reload` - 热重�?YOLO 模型

## 数据目录

- `violation_records/` - 存储的违规图�?
- `dmd_data/` - DMD 数据集文�?
- `dmd_frames/` - 抽取的帧图片
- `datasets/` - 训练数据�?
