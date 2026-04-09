# API 接口文档

本文档详细介绍驾驶员状态监控系统的后端 API 接口。

## 一、基础信息

| 项目 | 说明 |
|------|------|
| 基础 URL | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |
| WebSocket | ws://localhost:8000/api/stream/ws |

---

## 二、检测 API

### 2.1 单张图片检测

**端点**: `POST /api/detect`

**请求**:
```
Content-Type: multipart/form-data
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | File | 是 | 图片文件 |
| conf | Float | 否 | 置信度阈值 (0.0-1.0)，默认 0.45 |
| iou | Float | 否 | IoU 阈值 (0.0-1.0)，默认 0.5 |

**响应示例**:
```json
{
  "success": true,
  "detections": [
    {
      "class_id": 0,
      "class_name": "drowsy",
      "confidence": 0.85,
      "bbox": [100.0, 50.0, 200.0, 150.0]
    }
  ],
  "count": 1,
  "message": "检测到 1 个违规"
}
```

**cURL 示例**:
```bash
curl -X POST "http://localhost:8000/api/detect" \
  -F "file=@test.jpg" \
  -F "conf=0.45" \
  -F "iou=0.5"
```

---

### 2.2 批量图片检测

**端点**: `POST /api/detect/batch`

**请求**:
```
Content-Type: multipart/form-data
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| files | List[File] | 是 | 图片文件列表 |
| conf | Float | 否 | 置信度阈值 |
| iou | Float | 否 | IoU 阈值 |

**响应示例**:
```json
{
  "success": true,
  "total_files": 3,
  "total_detections": 5,
  "results": [
    {
      "success": true,
      "detections": [...],
      "count": 2,
      "image_path": "test1.jpg"
    }
  ]
}
```

---

### 2.3 获取检测类别

**端点**: `GET /api/detect/classes`

**响应示例**:
```json
{
  "classes": ["drowsy", "head drop", "phone", "smoking"],
  "all_available": ["awake", "drowsy", "yawn", "head drop", "phone", "smoking", "distracted"]
}
```

---

## 三、统计 API

### 3.1 获取统计数据

**端点**: `GET /api/stats`

**响应示例**:
```json
{
  "today": 5,
  "week": 23,
  "month": 87,
  "total": 156
}
```

---

### 3.2 获取违规记录列表

**端点**: `GET /api/violations`

**查询参数**:

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| limit | Int | 20 | 返回记录数 (1-100) |
| action | String | - | 按动作类型过滤 |

**响应示例**:
```json
{
  "records": [
    {
      "id": 1,
      "timestamp": "2026-04-02T14:28:48",
      "action": "drowsy",
      "image_path": "violation_records/20260402_142848_drowsy_0.85.jpg",
      "confidence": 0.85
    }
  ],
  "total": 20
}
```

---

### 3.3 获取违规记录详情

**端点**: `GET /api/violations/{violation_id}`

**响应示例**:
```json
{
  "id": 1,
  "timestamp": "2026-04-02T14:28:48",
  "action": "drowsy",
  "image_path": "violation_records/20260402_142848_drowsy_0.85.jpg",
  "confidence": 0.85
}
```

---

### 3.4 获取违规汇总

**端点**: `GET /api/summary`

**响应示例**:
```json
{
  "drowsy": 45,
  "phone": 32,
  "smoking": 18,
  "head drop": 12
}
```

---

### 3.5 删除违规记录

**端点**: `DELETE /api/violations/{violation_id}`

**响应示例**:
```json
{
  "success": true,
  "message": "记录 1 已删除"
}
```

---

### 3.6 清空所有记录

**端点**: `POST /api/clear`

**响应示例**:
```json
{
  "success": true,
  "message": "已清空 156 条违规记录",
  "deleted_count": 156
}
```

---

## 四、模型 API

### 4.1 获取模型配置

**端点**: `GET /api/model/config`

**响应示例**:
```json
{
  "confidence": 0.45,
  "iou": 0.5,
  "model_name": "yolo26n.pt",
  "device": "cuda",
  "is_loaded": true,
  "violation_classes": ["drowsy", "head drop", "phone", "smoking"]
}
```

---

### 4.2 更新模型配置

**端点**: `POST /api/model/config`

**请求体**:
```json
{
  "confidence": 0.5,
  "iou": 0.45
}
```

**响应示例**:
```json
{
  "confidence": 0.5,
  "iou": 0.45,
  "model_name": "yolo26n.pt",
  "device": "cuda",
  "is_loaded": true,
  "violation_classes": ["drowsy", "head drop", "phone", "smoking"]
}
```

---

### 4.3 热重载模型

**端点**: `POST /api/model/reload`

**查询参数**:

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| model_path | String | yolo26n.pt | 模型文件路径 |
| device | String | auto | 设备类型 (auto/cuda/cpu) |

**响应示例**:
```json
{
  "success": true,
  "model_path": "yolo26n.pt",
  "device": "cuda",
  "message": "模型 yolo26n.pt 加载成功"
}
```

---

### 4.4 获取模型信息

**端点**: `GET /api/model/info`

**响应示例**:
```json
{
  "loaded": true,
  "model_path": "yolo26n.pt",
  "device": "cuda",
  "model_info": {
    "is_loaded": true,
    "model_path": "yolo26n.pt",
    "device": "cuda"
  }
}
```

---

### 4.5 模型健康检查

**端点**: `GET /api/model/health`

**响应示例**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "yolo26n.pt",
  "device": "cuda",
  "cuda_available": true,
  "cuda_device_count": 1
}
```

---

## 五、视频流 API

### 5.1 获取流状态

**端点**: `GET /api/stream/status`

**响应示例**:
```json
{
  "status": "running",
  "fps": 25.5,
  "resolution": "1920x1080",
  "detections_count": 10
}
```

---

### 5.2 启动流服务

**端点**: `POST /api/stream/start`

**响应示例**:
```json
{
  "success": true,
  "status": "running",
  "message": "视频流服务已启动"
}
```

---

### 5.3 停止流服务

**端点**: `POST /api/stream/stop`

**响应示例**:
```json
{
  "success": true,
  "status": "stopped"
}
```

---

### 5.4 WebSocket 实时检测

**端点**: `WebSocket /api/stream/ws`

**连接 URL**: `ws://localhost:8000/api/stream/ws`

**发送数据**:
```json
{
  "frame": "base64编码的图片数据"
}
```

**接收数据**:
```json
{
  "detections": [
    {
      "class_id": 0,
      "class_name": "drowsy",
      "confidence": 0.85,
      "bbox": [100.0, 50.0, 200.0, 150.0]
    }
  ],
  "count": 1,
  "violations": [
    {
      "action": "drowsy",
      "confidence": 0.85,
      "bbox": [100.0, 50.0, 200.0, 150.0]
    }
  ],
  "violation_count": 1,
  "fps": 25.5,
  "process_time_ms": 45.2,
  "frame_id": 100,
  "timestamp": "2026-04-02 12:30:00"
}
```

**JavaScript 示例**:
```javascript
const ws = new WebSocket('ws://localhost:8000/api/stream/ws');

ws.onopen = () => {
  console.log('WebSocket connected');

  // 发送图片帧
  const frameData = base64Image; // Base64 编码的图片
  ws.send(JSON.stringify({ frame: frameData }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log('Detections:', result.detections);
  console.log('Violations:', result.violations);
};
```

---

## 六、错误响应

### 6.1 错误响应格式

```json
{
  "error": "错误信息",
  "detail": "详细错误描述",
  "timestamp": "2026-04-02T12:30:00"
}
```

### 6.2 常见错误码

| 状态码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

---

## 七、静态文件

违规图片可通过以下 URL 访问：

```
http://localhost:8000/violation_records/{filename}.jpg
```

---

*文档版本: 1.0*
*最后更新: 2026-04-02*