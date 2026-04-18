"""
视频流 API 路由
使用 WebSocket 实现实时帧传输
"""
import json
import time
import base64
import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
from datetime import datetime

from core.yolo_engine import yolo_engine
from config import settings, is_violation
from api.deps import get_stream_service
from services.detection_service import StreamService
from models.schemas import (
    StreamStatusResponse,
    StreamStartResponse,
    StreamStopResponse,
    WebSocketFrameResponse,
    DetectionResult
)


router = APIRouter(prefix="/api/stream", tags=["视频流"])


# 全局流服务实例
_stream_service: Optional[StreamService] = None


def get_stream_svc() -> StreamService:
    """获取流服务实例"""
    global _stream_service
    if _stream_service is None:
        from api.deps import get_db
        _stream_service = StreamService(get_db())
    return _stream_service


@router.get("/status", response_model=StreamStatusResponse)
async def get_stream_status():
    """
    获取视频流状态

    Returns:
        StreamStatusResponse: 流状态信息
    """
    service = get_stream_svc()
    status = service.get_status()

    return StreamStatusResponse(
        status=status["status"],
        fps=status["fps"],
        resolution=status["resolution"],
        detections_count=status["detections_count"]
    )


@router.post("/start", response_model=StreamStartResponse)
async def start_stream():
    """
    启动视频流服务

    Returns:
        StreamStartResponse: 启动结果
    """
    service = get_stream_svc()
    service.start()

    return StreamStartResponse(
        success=True,
        status="running",
        message="视频流服务已启动"
    )


@router.post("/stop", response_model=StreamStopResponse)
async def stop_stream():
    """
    停止视频流服务

    Returns:
        StreamStopResponse: 停止结果
    """
    service = get_stream_svc()
    service.stop()

    return StreamStopResponse(
        success=True,
        status="stopped"
    )


@router.websocket("/ws")
async def websocket_stream(websocket: WebSocket):
    """
    WebSocket 实时检测端点

    通信协议：
    1. 前端发送 Base64 编码的图片帧（JSON: {"frame": "base64..."}）
    2. 后端进行 YOLO 推理
    3. 后端返回检测结果（JSON: {"detections": [...], "count": N, "fps": X})

    断开连接时自动清理资源
    """
    # 接受连接
    await websocket.accept()

    # 获取流服务并启动
    service = get_stream_svc()
    service.start()

    # 性能统计
    frame_count = 0
    start_time = time.time()
    last_time = start_time

    # ======== 违规事件状态机 ========
    # 跟踪每个违规类别的「活跃事件」
    # key: 类名, value: {"last_seen": float} — 最后一次检测到的时间
    active_violations: dict[str, dict] = {}

    # 各类别冷却期（秒）：连续 N 秒未检测到才算事件结束，之后再检测到算新事件
    COOLDOWN_MAP: dict[str, float] = {
        "yawn":       10.0,
        "distracted": 10.0,
        "fatigue":    10.0,
        "phone":      15.0,
        "smoking":    15.0,
        "drinking":   15.0,
    }
    DEFAULT_COOLDOWN = 15.0

    # 获取数据库实例
    from api.deps import get_db
    import os
    db = get_db()

    print(f"🔌 WebSocket 客户端已连接")

    try:
        while True:
            # 接收前端数据
            data = await websocket.receive_text()

            # 解析 JSON
            try:
                payload = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({
                    "error": "Invalid JSON format",
                    "detections": []
                })
                continue

            # 提取 Base64 帧数据
            base64_frame = payload.get("frame")
            if not base64_frame:
                await websocket.send_json({
                    "error": "No frame data",
                    "detections": []
                })
                continue

            # 记录帧
            frame_count += 1
            service.increment_frame()
            current_time = time.time()

            # 计算 FPS
            elapsed = current_time - last_time
            fps = 1.0 / elapsed if elapsed > 0 else 0
            last_time = current_time

            # 处理时间
            process_start = time.time()

            # 解码图片
            try:
                # 移除 Data URL 前缀
                if "," in base64_frame:
                    base64_frame = base64_frame.split(",")[1]

                # Base64 -> numpy array
                img_bytes = base64.b64decode(base64_frame)
                img_array = np.frombuffer(img_bytes, dtype=np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

                if img is None:
                    raise ValueError("Image decode failed")

            except Exception as e:
                print(f"❌ 图片解码失败: {e}")
                await websocket.send_json({
                    "error": f"Image decode error: {str(e)}",
                    "detections": []
                })
                continue

            # 执行 YOLO 检测
            try:
                results = yolo_engine._model(
                    img,
                    conf=settings.default_confidence,
                    iou=settings.default_iou,
                    verbose=False
                )
                detections = yolo_engine._parse_results(results)

            except Exception as e:
                print(f"❌ YOLO 推理失败: {e}")
                detections = []

            # ======== 违规事件处理 ========
            now = time.time()
            violations = []        # 当前帧检测到的违规（用于实时画框）
            new_events = []        # 此帧新产生的事件（用于前端计数器+1）

            # 1) 先清理已过期的活跃事件
            expired = [k for k, v in active_violations.items()
                       if now - v["last_seen"] > COOLDOWN_MAP.get(k, DEFAULT_COOLDOWN)]
            for k in expired:
                print(f"📋 违规事件结束: {k} (冷却期到)")
                del active_violations[k]

            # 2) 处理当前帧的违规检测（检测框照常每帧返回）
            for det in detections:
                if is_violation(det["class_name"]):
                    action = det["class_name"]
                    confidence = det["confidence"]
                    violations.append({
                        "action": action,
                        "confidence": confidence,
                        "bbox": det["bbox"]
                    })

                    if action in active_violations:
                        # 已有活跃事件 → 只更新 last_seen，不新增记录
                        active_violations[action]["last_seen"] = now
                    else:
                        # 新事件开始！
                        active_violations[action] = {"last_seen": now}
                        new_events.append(action)
                        service.add_detection()

                        # 截图 + 入库
                        try:
                            violation_dir = settings.violation_dir
                            os.makedirs(violation_dir, exist_ok=True)
                            ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                            safe_action = action.replace(" ", "_")
                            img_filename = f"{ts_str}_{safe_action}_{confidence:.2f}.jpg"
                            img_path = os.path.join(violation_dir, img_filename)

                            # 带检测框的截图
                            annotated = img.copy()
                            for d in detections:
                                bx1, by1, bx2, by2 = [int(v) for v in d["bbox"]]
                                color = (0, 0, 255) if is_violation(d["class_name"]) else (0, 255, 0)
                                cv2.rectangle(annotated, (bx1, by1), (bx2, by2), color, 2)
                                lbl = f"{d['class_name']} {d['confidence']:.0%}"
                                cv2.putText(annotated, lbl, (bx1, by1 - 6),
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                            cv2.imwrite(img_path, annotated)

                            db.insert_violation(
                                action=action,
                                image_path=img_path,
                                confidence=confidence,
                                source="stream"
                            )
                            cooldown = COOLDOWN_MAP.get(action, DEFAULT_COOLDOWN)
                            print(f"📝 新违规事件: {action} ({confidence:.2f}) [冷却期 {cooldown}s]")
                        except Exception as save_err:
                            print(f"⚠️ 违规记录保存失败: {save_err}")

            # 计算处理时间
            process_time = time.time() - process_start

            # 组装响应
            response = {
                "detections": [
                    {
                        "class_id": det["class_id"],
                        "class_name": det["class_name"],
                        "confidence": round(det["confidence"], 3),
                        "bbox": [round(x, 1) for x in det["bbox"]]
                    }
                    for det in detections
                ],
                "count": len(detections),
                "violations": violations,
                "violation_count": len(violations),
                "new_event_count": len(new_events),
                "active_violations": list(active_violations.keys()),
                "fps": round(fps, 1),
                "process_time_ms": round(process_time * 1000, 1),
                "frame_id": frame_count,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            # 发送结果回前端
            await websocket.send_json(response)

    except WebSocketDisconnect:
        print(f"🔌 WebSocket 客户端断开连接 (共处理 {frame_count} 帧)")
        service.stop()

    except Exception as e:
        print(f"❌ WebSocket 异常: {e}")
        service.stop()

    finally:
        # 确保流服务停止
        service.stop()
        print(f"🛑 WebSocket 连接已清理")


@router.websocket("/ws/dummy")
async def websocket_dummy(websocket: WebSocket):
    """
    WebSocket Dummy 端点（用于测试）

    接收前端图片帧，打印日志，返回空结果
    """
    await websocket.accept()
    print(f"🔌 Dummy WebSocket 客户端已连接")

    try:
        while True:
            data = await websocket.receive_text()

            # 解析 JSON
            try:
                payload = json.loads(data)
                frame_data = payload.get("frame", "")[:100]  # 只打印前100字符
                print(f"📷 收到帧数据: {frame_data}...")

            except json.JSONDecodeError:
                print(f"❌ 收到无效 JSON: {data[:100]}")

            # 返回空结果
            await websocket.send_json({
                "detections": [],
                "count": 0,
                "message": "Dummy endpoint - no detection"
            })

    except WebSocketDisconnect:
        print(f"🔌 Dummy WebSocket 客户端断开连接")

    except Exception as e:
        print(f"❌ Dummy WebSocket 异常: {e}")
