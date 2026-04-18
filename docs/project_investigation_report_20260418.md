# 驾驶员状态监控系统项目探查报告

> 生成日期：2026-04-18  
> 探查范围：`E:/GraduationProject`  
> 目标：梳理项目现状、架构、数据与模型资产、运行验证结果，并给出后续修复优先级。

## 1. 总体结论

本项目是一个围绕驾驶员状态监控的前后端一体系统：后端使用 FastAPI + Ultralytics YOLOv8-CBAM 完成图片、视频和 WebSocket 实时帧检测；前端使用 React 18 + TypeScript + Vite 构建监控看板、离线检测、统计报告和模型调参界面；本地 SQLite 记录违规事件并保存违规截图。

当前项目主线已经比较完整，具备以下能力：

- 后端按 `api/routes`、`services`、`models`、`core` 分层，YOLO 模型通过单例引擎统一加载与推理。
- 实时流接口已实现事件冷却机制，能够减少同一违规行为在连续帧中重复计数。
- 离线图片、批量图片、离线视频、统计查询、CSV 导出、模型配置与健康检查端点已具备。
- 前端看板已包含实时监控、离线上传、数据报告、模型参数调整、语音告警、疲劳等级辅助逻辑等模块。
- 当前部署模型 `backend/dms_yolov8_cbam_7class2/weights/best.pt` 存在且大小约 52.7 MB，训练记录显示最终 mAP50 约 97.39%，mAP50-95 约 71.45%。

但项目也存在若干会影响演示或联调的关键问题：

- 前端 `npm run build` 当前失败，原因是 `tsconfig.json` 启用了 `noUnusedLocals`，而 `Dashboard.tsx` 存在未使用导入与状态变量。
- 前后端模型配置接口字段不一致：前端发送 `{ conf, iou }`，后端要求 `{ confidence, iou }`。
- 前端模型热重载以 JSON body 发送 `{ path, device }`，后端当前按 query 参数接收 `model_path` 和 `device`。
- 前端告警类别、统计映射仍保留 `drowsy`、`head drop`，但 7 类模型当前返回 `fatigue`、`drinking` 等类别，导致语音告警和报表分类不完整。
- 当前数据集数量与部分项目说明中的历史数字不一致，需要统一文档口径。

## 2. 仓库结构

```text
E:/GraduationProject/
├── backend/                         # FastAPI 后端与当前部署模型
│   ├── main.py                       # FastAPI 入口、CORS、路由挂载、静态截图目录
│   ├── config.py                     # 模型路径、阈值、违规类别、数据库与目录配置
│   ├── core/yolo_engine.py           # YOLO 单例引擎
│   ├── services/detection_service.py # 图片/视频检测、实时流状态、统计服务
│   ├── models/database.py            # SQLite 表结构与查询
│   ├── models/schemas.py             # Pydantic 请求/响应模型
│   ├── api/routes/                   # detect、stream、stats、model 路由
│   ├── dms_records.db                # SQLite 数据库
│   └── dms_yolov8_cbam_7class2/      # 当前 7 类 CBAM 模型训练输出
├── frontend/                         # React + TypeScript + Vite 前端
│   ├── package.json
│   └── src/
│       ├── pages/                    # Dashboard、Login
│       ├── components/dashboard/      # 实时监控、离线检测、报告、调参等
│       ├── services/                 # Axios API 封装
│       ├── hooks/                    # 语音告警、疲劳等级
│       ├── config/alertConfig.ts      # 语音告警类别配置
│       └── types/index.ts             # 前端类型定义
├── autodl_upload/merged_dataset_v2/   # 当前 AutoDL 训练数据副本
├── training_results/                 # 训练结果与可视化输出
├── scripts/                          # 数据处理、训练与校验脚本
├── docs/                             # 项目文档，本报告位于此目录
├── openspec/                         # OpenSpec 变更与规格记录
└── tests/                            # 实验/验证脚本
```

文件粗略统计：

| 区域 | 数量/状态 |
|---|---:|
| 后端 Python 文件 | 17 |
| 前端 TS/TSX 文件 | 26 |
| `scripts/validators` 校验脚本 | 35 |
| `docs` 下 Markdown 文档 | 45 |
| 当前数据库 `violations` 记录 | 118 |
| 当前数据库 `detections` 记录 | 0 |

## 3. 技术栈

| 层级 | 当前使用 |
|---|---|
| 后端框架 | FastAPI、Uvicorn |
| 模型推理 | Ultralytics YOLO、PyTorch、OpenCV、NumPy |
| 配置管理 | pydantic-settings |
| 数据库 | SQLite |
| 前端框架 | React 18、TypeScript、Vite |
| UI/交互 | Tailwind CSS、Framer Motion、Lucide React |
| 图表 | Recharts |
| 网络通信 | Axios、WebSocket |

## 4. 后端架构

后端入口位于 `backend/main.py`，主要职责是创建 FastAPI 应用、挂载 CORS、注册四组路由、挂载 `/violation_records` 静态目录，并在 startup 阶段加载 YOLO 模型。

核心分层如下：

```mermaid
flowchart TD
    Client["前端或 API 调用方"] --> Routes["api/routes"]
    Routes --> Services["services/detection_service.py"]
    Services --> Engine["core/yolo_engine.py"]
    Services --> DB["models/database.py"]
    Engine --> Model["YOLOv8-CBAM best.pt"]
    DB --> SQLite["dms_records.db"]
    Services --> Records["violation_records 截图目录"]
```

### 4.1 配置

`backend/config.py` 中的关键配置：

- 当前模型路径：`dms_yolov8_cbam_7class2/weights/best.pt`
- 默认置信度：`0.55`
- 默认 IoU：`0.4`
- 违规类别：`fatigue`、`phone`、`smoking`、`distracted`、`yawn`、`drinking`
- 正常类别：`awake`
- 允许跨域来源：`localhost:5173`、`5174`、`5175`
- 图片大小限制：10 MB
- 视频大小限制：200 MB

### 4.2 YOLO 引擎

`backend/core/yolo_engine.py` 使用单例模式维护模型实例，提供：

- `load_model(model_path, device="auto")`
- `detect(image_source, conf, iou)`
- `_parse_results(results)`
- `reload_model(model_path, device="auto")`
- `model_info`、`class_names` 等状态属性

推理结果统一转换为：

```json
{
  "class_id": 2,
  "class_name": "fatigue",
  "confidence": 0.85,
  "bbox": [x1, y1, x2, y2]
}
```

### 4.3 检测服务

`backend/services/detection_service.py` 包含三类服务：

- `DetectionService`：离线图片检测、离线视频抽帧检测、base64 图像检测、违规截图保存。
- `StreamService`：实时流状态、帧计数、检测计数和 FPS 统计。
- `StatsService`：统计查询与违规记录列表。

实时 WebSocket 路由中另外实现了违规事件状态机：

- `active_violations` 跟踪正在持续的违规类别。
- `COOLDOWN_MAP` 为不同类别设置 10 到 15 秒冷却期。
- 同一类别在冷却期内重复出现只更新 `last_seen`，不新增数据库记录。
- 只有新事件开始时才截图、入库并增加 `new_event_count`。

这一逻辑对实时监控很关键，能避免每 200 ms 一帧推理时统计数字爆炸。

## 5. API 现状

主要接口如下：

| 模块 | 方法与路径 | 说明 |
|---|---|---|
| 检测 | `POST /api/detect` | 单张图片检测 |
| 检测 | `POST /api/detect/batch` | 批量图片检测 |
| 检测 | `POST /api/detect/video` | 上传视频并按约每秒一帧检测 |
| 检测 | `GET /api/detect/classes` | 返回违规类别与模型类别 |
| 实时流 | `WebSocket /api/stream/ws` | 实时帧推理 |
| 实时流 | `WebSocket /api/stream/ws/dummy` | 空结果测试端点 |
| 实时流 | `GET /api/stream/status` | 流状态 |
| 实时流 | `POST /api/stream/start` | 启动流状态 |
| 实时流 | `POST /api/stream/stop` | 停止流状态 |
| 统计 | `GET /api/stats` | 今日/近 7 天/近 30 天/总数统计 |
| 统计 | `GET /api/stats/daily?days=N` | 每日趋势 |
| 统计 | `GET /api/stats/export` | CSV 导出 |
| 统计 | `GET /api/violations` | 违规记录列表，支持 `action` 与 `source` 过滤 |
| 统计 | `GET /api/violations/{id}` | 单条违规记录 |
| 统计 | `DELETE /api/violations/{id}` | 删除记录 |
| 统计 | `POST /api/clear` | 清空违规记录 |
| 模型 | `GET /api/model/config` | 当前阈值与模型状态 |
| 模型 | `POST /api/model/config` | 更新置信度与 IoU |
| 模型 | `POST /api/model/reload` | 热重载模型 |
| 模型 | `GET /api/model/info` | 模型详情 |
| 模型 | `GET /api/model/health` | 模型健康检查 |

注意：`/api/stats`、`/api/summary` 和趋势查询当前只统计 `source = 'stream'` 的记录；离线检测记录虽然会写入 `violations`，但不会计入这些实时监控 KPI。这可以是产品设计，也可能需要在前端明确区分“实时监控统计”和“全部违规统计”。

## 6. 前端架构

前端主界面位于 `frontend/src/pages/Dashboard.tsx`，通过 Bento Grid 组织多个功能模块：

- `VideoMonitor.tsx`：调用浏览器摄像头，按约 5 FPS 抽帧，经 WebSocket 发送后端，渲染检测框并触发语音播报。
- `OfflineDetect.tsx`：支持图片/视频拖拽上传，调用离线检测接口，并在图片预览上按检测框渲染结果。
- `DataReport.tsx`：拉取统计、趋势、分类汇总、实时/离线违规记录，并用 Recharts 展示。
- `ModelTuning.tsx`：读取和更新模型置信度、IoU，展示模型健康状态。
- `useVoiceAlert.ts`：语音播报告警。
- `useFatigueLevel.ts`：根据最近检测事件推导疲劳等级。

前端接口封装位于：

- `frontend/src/services/api.ts`
- `frontend/src/services/detectService.ts`
- `frontend/src/services/statsService.ts`
- `frontend/src/services/modelService.ts`

## 7. 数据、模型与训练资产

### 7.1 当前部署模型

| 项目 | 内容 |
|---|---|
| 部署路径 | `backend/dms_yolov8_cbam_7class2/weights/best.pt` |
| 文件大小 | 52,703,491 bytes |
| 最后修改 | 2026-04-15 22:04:44 |
| 类别数 | 7 |
| 类别 | `awake`, `distracted`, `fatigue`, `drinking`, `phone`, `smoking`, `yawn` |

`backend/dms_yolov8_cbam_7class2/results.csv` 末行显示第 100 epoch 指标约为：

| 指标 | 数值 |
|---|---:|
| Precision | 0.94633 |
| Recall | 0.94157 |
| mAP50 | 0.97390 |
| mAP50-95 | 0.71454 |

### 7.2 训练配置

`backend/dms_yolov8_cbam_7class2/args.yaml` 显示：

- 模型配置：`/root/autodl_upload/yolov8_cbam.yaml`
- 数据配置：`/root/autodl_upload/merged_dataset_v2/data.yaml`
- epochs：100
- batch：16
- imgsz：640
- optimizer：AdamW
- device：`0`
- cache：true
- pretrained：true
- AMP：true
- mosaic：1.0
- mixup：0.1
- close_mosaic：10

### 7.3 当前 AutoDL 数据副本

`autodl_upload/merged_dataset_v2/data.yaml` 定义：

```yaml
nc: 7
names:
  0: awake
  1: distracted
  2: fatigue
  3: drinking
  4: phone
  5: smoking
  6: yawn
```

当前文件数量探查结果：

| Split | images | labels |
|---|---:|---:|
| train | 24,616 | 24,616 |
| valid | 2,607 | 2,607 |
| test | 2,638 | 2,638 |
| 合计 | 29,861 | 29,861 |

说明：这与部分项目说明里“22,558 对”的历史数字不一致，建议后续统一 README、AGENTS、论文材料和训练报告中的数据版本口径。

### 7.4 训练结果目录

`training_results/dms_yolov8_cbam_7class6/` 中保留了完整训练可视化和多个 checkpoint：

- `best.pt`、`last.pt`
- `epoch0.pt` 到 `epoch90.pt`
- PR/P/R/F1 曲线
- confusion matrix
- train/val batch 可视化图
- `results.csv`

该目录末行结果约为 mAP50 0.92248、mAP50-95 0.64114，低于当前部署的 `dms_yolov8_cbam_7class2` 记录。

## 8. 数据库现状

数据库路径：`backend/dms_records.db`

当前表：

- `violations`
- `detections`

当前记录：

| 表 | 记录数 |
|---|---:|
| `violations` | 118 |
| `detections` | 0 |

`violations` 当前包含历史类别与新类别混合记录，例如：

- 新 7 类模型类别：`fatigue`、`drinking`、`distracted`、`phone`、`smoking`、`yawn`
- 历史类别：`drowsy`、`head drop`

这说明数据库历史数据和当前模型类别体系没有完全迁移。如果报表要长期准确，建议增加类别归一化层或一次性数据迁移脚本。

## 9. 验证结果

### 9.1 后端语法检查

执行：

```powershell
python -m py_compile backend\main.py backend\config.py backend\core\yolo_engine.py backend\models\database.py backend\models\schemas.py backend\services\detection_service.py backend\api\routes\detect.py backend\api\routes\stats.py backend\api\routes\model.py backend\api\routes\stream.py
```

结果：通过。

### 9.2 前端构建

执行：

```powershell
npm run build
```

结果：失败，TypeScript 报错集中在 `frontend/src/pages/Dashboard.tsx`：

- `FatigueIndicator` 未使用。
- `Cpu`、`Zap`、`Crosshair` 未使用。
- `CartesianGrid` 未使用。
- `modelLoaded`、`modelDevice` 未使用。
- `voiceHistory` 未使用。

失败原因不是 Vite 打包阶段，而是 `tsconfig.json` 开启了 `noUnusedLocals: true`，TypeScript 对未使用本地变量严格报错。

## 10. 主要问题与风险

### P0：前端生产构建失败

影响：无法稳定生成生产包，也会影响答辩演示前的部署检查。

建议：

- 清理 `Dashboard.tsx` 未使用导入与状态变量；或如果这些变量将用于 UI，补齐展示逻辑。
- 保持 `noUnusedLocals` 开启，避免为了通过构建降低类型质量。

### P0：模型配置接口字段不一致

位置：

- 前端：`frontend/src/services/modelService.ts`
- 后端：`backend/api/routes/model.py`

现状：

- 前端 `updateConfig(conf, iou)` 发送 `{ conf, iou }`。
- 后端 `ModelConfigRequest` 要求 `{ confidence, iou }`。

影响：模型调参保存大概率返回 422，前端显示保存失败。

建议：

- 前端改为 `api.post('/api/model/config', { confidence: conf, iou })`。
- 或后端兼容 `conf` 别名，但建议以前端跟随后端模型字段为主。

### P0：模型热重载接口调用方式不一致

位置：

- 前端：`frontend/src/services/modelService.ts`
- 后端：`backend/api/routes/model.py`

现状：

- 前端发送 JSON body：`{ path, device }`。
- 后端函数签名是 `reload_model(model_path: str = None, device: str = "auto")`，FastAPI 会把这类标量参数默认解析为 query 参数。

影响：前端传入的路径可能不会被后端读取，热重载功能不可预期。

建议：

- 后端改用已有但当前未使用的 `ModelReloadRequest` 作为 body。
- 字段统一为 `model_path`、`device`。

### P1：类别体系没有完全统一

位置：

- `backend/config.py`
- `frontend/src/config/alertConfig.ts`
- `frontend/src/components/dashboard/DataReport.tsx`
- `frontend/src/pages/Dashboard.tsx`
- `frontend/src/types/index.ts`
- `backend/dms_records.db`

现状：

- 后端 7 类模型返回 `fatigue`、`drinking`。
- 前端告警配置仍含 `drowsy`、`head drop`，缺少 `fatigue`、`drinking`。
- 报表映射和颜色也保留历史类别。
- 数据库已有历史 `drowsy`、`head drop` 记录。

影响：

- `fatigue` 可能不会触发语音告警。
- `drinking` 可能不会触发语音告警，也可能不会在图表中以正确中文展示。
- 历史记录和当前记录混杂会影响趋势与分类统计。

建议：

- 统一当前模型标准类别：`awake`、`distracted`、`fatigue`、`drinking`、`phone`、`smoking`、`yawn`。
- 前端配置增加 `fatigue`、`drinking`。
- 若保留历史数据，建立兼容映射：`drowsy -> fatigue`、`head drop -> fatigue` 或单独标注为历史类别。
- 类型定义中使用 `class_id`、`class_name`、`image_path` 等后端实际字段。

### P1：统计口径需要明确

现状：

- `get_stats`、`get_daily_counts`、`get_violation_by_action` 均只统计 `source = 'stream'`。
- 离线检测记录会入库，但不会进入首页 KPI 与趋势。

影响：

- 用户可能误解“总违规数”为全部记录。
- 离线检测结果和实时监控结果在报表中口径不一致。

建议：

- UI 明确展示“实时监控统计”。
- 或后端增加参数：`source=stream|offline|all`，前端按场景选择。

### P1：模型 reload 路径一致性

启动时模型路径会通过 `backend` 基准路径拼接；但热重载时 `reload_model` 直接把传入路径交给 YOLO。若调用方传相对路径，当前工作目录不同可能导致加载失败。

建议：

- 在 `/api/model/reload` 中对相对路径统一按 `backend` 目录解析。
- 响应中返回最终 resolved path，方便排查。

### P2：文档与数据版本口径不一致

当前 `autodl_upload/merged_dataset_v2` 探查结果为 29,861 对 images/labels；部分说明仍记录 22,558 对。建议确定最终论文/答辩使用的数据版本，并更新：

- `README.md`
- `AGENTS.md`
- `docs/data/数据集说明.md`
- `docs/dataset_report.md`
- 训练报告与论文对照清单

### P2：临时脚本和大文件需要治理

现状：

- 根目录和 `scripts/validators` 下存在大量一次性校验、修复、审计脚本。
- 仓库中存在大型 zip 与模型/训练资产。
- `git status` 显示当前工作区已有大量未提交或未跟踪文件。

建议：

- 将可复用脚本归档到 `scripts/` 并补充 README。
- 将一次性脚本迁移到 `scripts/archive/` 或删除。
- 明确模型、数据、zip 的 Git/LFS/外部存储策略。
- 在清理前先确认哪些文件已被论文、报告或训练流程引用。

## 11. 建议修复顺序

1. 修复前端构建失败：清理 `Dashboard.tsx` 未使用项。
2. 修复模型配置接口：统一 `confidence/iou` 字段。
3. 修复模型热重载接口：统一请求体协议，并规范相对路径解析。
4. 统一 7 类模型类别：前端告警、报表、颜色、类型全部跟随后端。
5. 明确统计口径：实时、离线、全部三种视图至少在接口或 UI 上可区分。
6. 统一数据版本文档：确认 29,861 对是否为最终训练数据口径。
7. 清理脚本与大文件：先建归档清单，再做删除或迁移。

## 12. 推荐验收清单

完成下一轮修复后，建议至少执行：

```powershell
# 后端语法检查
python -m py_compile backend\main.py backend\config.py backend\core\yolo_engine.py backend\models\database.py backend\models\schemas.py backend\services\detection_service.py backend\api\routes\detect.py backend\api\routes\stats.py backend\api\routes\model.py backend\api\routes\stream.py

# 前端构建
cd E:/GraduationProject/frontend
npm run build

# 后端启动
conda activate yolov8_cbam
cd E:/GraduationProject/backend
python main.py
```

手工联调建议：

- 打开 `http://localhost:8000/docs` 检查接口文档。
- 打开 `http://localhost:5173` 检查前端页面。
- 上传一张图片，确认返回 `class_name` 并能显示检测框。
- 启动实时监控，确认 WebSocket 返回 `new_event_count`、`active_violations`。
- 调整模型阈值并保存，确认 `/api/model/config` 返回更新后的 `confidence` 与 `iou`。
- 在报告页检查 `fatigue`、`drinking` 的中文展示、颜色、语音告警和统计分类。

## 13. 总结

项目当前已具备毕业设计/答辩演示所需的核心闭环：模型训练资产、后端推理服务、实时 WebSocket、离线检测、截图入库、统计报表和前端交互基本齐全。短板主要集中在联调协议、类别命名迁移、构建严格性和文档版本口径上。优先处理 P0/P1 项后，项目会从“功能基本成型”进入“可稳定演示和可维护交付”的状态。
