# API 鎺ュ彛鏂囨。

鏈�鏂囨。璇︾粏浠嬬粛椹鹃┒鍛樼姸鎬佺洃鎺х郴缁熺殑鍚庣�� API 鎺ュ彛銆�

## 涓�銆佸熀纭�淇℃伅

| 椤圭洰 | 璇存槑 |
|------|------|
| 鍩虹�� URL | http://localhost:8000 |
| API 鏂囨。 | http://localhost:8000/docs |
| WebSocket | ws://localhost:8000/api/stream/ws |

---

## 浜屻�佹��娴� API

### 2.1 鍗曞紶鍥剧墖妫�娴�

**绔�鐐�**: `POST /api/detect`

**璇锋眰**:
```
Content-Type: multipart/form-data
```

| 鍙傛暟 | 绫诲瀷 | 蹇呭～ | 璇存槑 |
|------|------|------|------|
| file | File | 鏄� | 鍥剧墖鏂囦欢 |
| conf | Float | 鍚� | 缃�淇″害闃堝�� (0.0-1.0)锛岄粯璁� 0.45 |
| iou | Float | 鍚� | IoU 闃堝�� (0.0-1.0)锛岄粯璁� 0.5 |

**鍝嶅簲绀轰緥**:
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
  "message": "妫�娴嬪埌 1 涓�杩濊��"
}
```

**cURL 绀轰緥**:
```bash
curl -X POST "http://localhost:8000/api/detect" \
  -F "file=@test.jpg" \
  -F "conf=0.45" \
  -F "iou=0.5"
```

---

### 2.2 鎵归噺鍥剧墖妫�娴�

**绔�鐐�**: `POST /api/detect/batch`

**璇锋眰**:
```
Content-Type: multipart/form-data
```

| 鍙傛暟 | 绫诲瀷 | 蹇呭～ | 璇存槑 |
|------|------|------|------|
| files | List[File] | 鏄� | 鍥剧墖鏂囦欢鍒楄〃 |
| conf | Float | 鍚� | 缃�淇″害闃堝�� |
| iou | Float | 鍚� | IoU 闃堝�� |

**鍝嶅簲绀轰緥**:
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

### 2.3 鑾峰彇妫�娴嬬被鍒�

**绔�鐐�**: `GET /api/detect/classes`

**鍝嶅簲绀轰緥**:
```json
{
  "classes": ["drowsy", "head drop", "phone", "smoking"],
  "all_available": ["awake", "drowsy", "yawn", "head drop", "phone", "smoking", "distracted"]
}
```

---

## 涓夈�佺粺璁� API

### 3.1 鑾峰彇缁熻�℃暟鎹�

**绔�鐐�**: `GET /api/stats`

**鍝嶅簲绀轰緥**:
```json
{
  "today": 5,
  "week": 23,
  "month": 87,
  "total": 156
}
```

---

### 3.2 鑾峰彇杩濊�勮�板綍鍒楄〃

**绔�鐐�**: `GET /api/violations`

**鏌ヨ�㈠弬鏁�**:

| 鍙傛暟 | 绫诲瀷 | 榛樿�ゅ�� | 璇存槑 |
|------|------|--------|------|
| limit | Int | 20 | 杩斿洖璁板綍鏁� (1-100) |
| action | String | - | 鎸夊姩浣滅被鍨嬭繃婊� |

**鍝嶅簲绀轰緥**:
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

### 3.3 鑾峰彇杩濊�勮�板綍璇︽儏

**绔�鐐�**: `GET /api/violations/{violation_id}`

**鍝嶅簲绀轰緥**:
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

### 3.4 鑾峰彇杩濊�勬眹鎬�

**绔�鐐�**: `GET /api/summary`

**鍝嶅簲绀轰緥**:
```json
{
  "drowsy": 45,
  "phone": 32,
  "smoking": 18,
  "head drop": 12
}
```

---

### 3.5 鍒犻櫎杩濊�勮�板綍

**绔�鐐�**: `DELETE /api/violations/{violation_id}`

**鍝嶅簲绀轰緥**:
```json
{
  "success": true,
  "message": "璁板綍 1 宸插垹闄�"
}
```

---

### 3.6 娓呯┖鎵�鏈夎�板綍

**绔�鐐�**: `POST /api/clear`

**鍝嶅簲绀轰緥**:
```json
{
  "success": true,
  "message": "宸叉竻绌� 156 鏉¤繚瑙勮�板綍",
  "deleted_count": 156
}
```

---

## 鍥涖�佹ā鍨� API

### 4.1 鑾峰彇妯″瀷閰嶇疆

**绔�鐐�**: `GET /api/model/config`

**鍝嶅簲绀轰緥**:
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

### 4.2 鏇存柊妯″瀷閰嶇疆

**绔�鐐�**: `POST /api/model/config`

**璇锋眰浣�**:
```json
{
  "confidence": 0.5,
  "iou": 0.45
}
```

**鍝嶅簲绀轰緥**:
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

### 4.3 鐑�閲嶈浇妯″瀷

**绔�鐐�**: `POST /api/model/reload`

**鏌ヨ�㈠弬鏁�**:

| 鍙傛暟 | 绫诲瀷 | 榛樿�ゅ�� | 璇存槑 |
|------|------|--------|------|
| model_path | String | yolo26n.pt | 妯″瀷鏂囦欢璺�寰� |
| device | String | auto | 璁惧�囩被鍨� (auto/cuda/cpu) |

**鍝嶅簲绀轰緥**:
```json
{
  "success": true,
  "model_path": "yolo26n.pt",
  "device": "cuda",
  "message": "妯″瀷 yolo26n.pt 鍔犺浇鎴愬姛"
}
```

---

### 4.4 鑾峰彇妯″瀷淇℃伅

**绔�鐐�**: `GET /api/model/info`

**鍝嶅簲绀轰緥**:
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

### 4.5 妯″瀷鍋ュ悍妫�鏌�

**绔�鐐�**: `GET /api/model/health`

**鍝嶅簲绀轰緥**:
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

## 浜斻�佽�嗛�戞祦 API

### 5.1 鑾峰彇娴佺姸鎬�

**绔�鐐�**: `GET /api/stream/status`

**鍝嶅簲绀轰緥**:
```json
{
  "status": "running",
  "fps": 25.5,
  "resolution": "1920x1080",
  "detections_count": 10
}
```

---

### 5.2 鍚�鍔ㄦ祦鏈嶅姟

**绔�鐐�**: `POST /api/stream/start`

**鍝嶅簲绀轰緥**:
```json
{
  "success": true,
  "status": "running",
  "message": "瑙嗛�戞祦鏈嶅姟宸插惎鍔�"
}
```

---

### 5.3 鍋滄�㈡祦鏈嶅姟

**绔�鐐�**: `POST /api/stream/stop`

**鍝嶅簲绀轰緥**:
```json
{
  "success": true,
  "status": "stopped"
}
```

---

### 5.4 WebSocket 瀹炴椂妫�娴�

**绔�鐐�**: `WebSocket /api/stream/ws`

**杩炴帴 URL**: `ws://localhost:8000/api/stream/ws`

**鍙戦�佹暟鎹�**:
```json
{
  "frame": "base64缂栫爜鐨勫浘鐗囨暟鎹�"
}
```

**鎺ユ敹鏁版嵁**:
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

**JavaScript 绀轰緥**:
```javascript
const ws = new WebSocket('ws://localhost:8000/api/stream/ws');

ws.onopen = () => {
  console.log('WebSocket connected');

  // 鍙戦�佸浘鐗囧抚
  const frameData = base64Image; // Base64 缂栫爜鐨勫浘鐗�
  ws.send(JSON.stringify({ frame: frameData }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log('Detections:', result.detections);
  console.log('Violations:', result.violations);
};
```

---

## 鍏�銆侀敊璇�鍝嶅簲

### 6.1 閿欒��鍝嶅簲鏍煎紡

```json
{
  "error": "閿欒��淇℃伅",
  "detail": "璇︾粏閿欒��鎻忚堪",
  "timestamp": "2026-04-02T12:30:00"
}
```

### 6.2 甯歌�侀敊璇�鐮�

| 鐘舵�佺爜 | 璇存槑 |
|--------|------|
| 400 | 璇锋眰鍙傛暟閿欒�� |
| 404 | 璧勬簮涓嶅瓨鍦� |
| 500 | 鏈嶅姟鍣ㄥ唴閮ㄩ敊璇� |

---

## 涓冦�侀潤鎬佹枃浠�

杩濊�勫浘鐗囧彲閫氳繃浠ヤ笅 URL 璁块棶锛�

```
http://localhost:8000/violation_records/{filename}.jpg
```

---

*鏂囨。鐗堟湰: 1.0*
*鏈�鍚庢洿鏂�: 2026-04-02*