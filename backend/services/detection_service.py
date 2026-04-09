"""
检测服务层
处理图像检测、违规记录保存等业务逻辑
"""
import os
import uuid
import base64
import shutil
import time
from typing import Dict, List, Optional
from datetime import datetime

import aiofiles
import cv2
import numpy as np

from config import settings, is_violation
from core.yolo_engine import yolo_engine
from models.database import Database


class DetectionService:
    """检测服务"""

    def __init__(self, db: Database):
        self.db = db
        self.violation_dir = settings.violation_dir

    async def detect_image(
        self,
        file_content: bytes,
        conf: float = None,
        iou: float = None
    ) -> Dict:
        """
        检测图片（离线模式）

        Args:
            file_content: 图片二进制数据
            conf: 置信度阈值（可选，默认读取配置）
            iou: IoU 阈值（可选，默认读取配置）

        Returns:
            检测结果字典
        """
        # 使用默认值
        conf = conf or settings.default_confidence
        iou = iou or settings.default_iou

        # 保存临时文件
        temp_filename = f"temp_{uuid.uuid4()}.jpg"
        temp_path = os.path.join(settings.temp_dir, temp_filename)

        # 确保临时目录存在
        os.makedirs(settings.temp_dir, exist_ok=True)

        try:
            # 写入临时文件
            async with aiofiles.open(temp_path, 'wb') as f:
                await f.write(file_content)

            # 执行 YOLO 检测
            detections = yolo_engine.detect(temp_path, conf=conf, iou=iou)

            # 处理违规记录
            violations = []
            for det in detections:
                class_name = det["class_name"]
                if is_violation(class_name):
                    # 保存带检测框的违规图片
                    saved_path = self._save_violation_image(
                        temp_path,
                        class_name,
                        det["confidence"],
                        all_detections=detections
                    )
                    # 记录到数据库
                    record_id = self.db.insert_violation(
                        action=class_name,
                        image_path=saved_path,
                        confidence=det["confidence"],
                        source="offline"
                    )
                    violations.append({
                        "id": record_id,
                        "action": class_name,
                        "confidence": det["confidence"],
                        "image_path": saved_path
                    })

            return {
                "success": True,
                "detections": detections,
                "violations": violations,
                "violation_count": len(violations),
                "count": len(detections)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "detections": [],
                "violations": [],
                "violation_count": 0,
                "count": 0
            }

        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)

    async def detect_video(
        self,
        file_path: str,
        conf: float = None,
        iou: float = None
    ) -> Dict:
        """从文件中提取视频帧进行检测，每秒处理一帧"""
        conf = conf or settings.default_confidence
        iou = iou or settings.default_iou

        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            return {"success": False, "error": "无法打开视频文件", "count": 0}

        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = int(round(fps)) if fps and fps > 0 else 30
        if frame_interval < 1: frame_interval = 1

        frame_count = 0
        total_violations = 0
        all_detections = []
        violations = []

        try:
            while True:
                ret, frame = cap.read()
                if not ret: break

                if frame_count % frame_interval == 0:
                    results = yolo_engine._model(frame, conf=conf, iou=iou, verbose=False)
                    detections = yolo_engine._parse_results(results)

                    if detections:
                        all_detections.extend(detections)

                    for det in detections:
                        class_name = det["class_name"]
                        if is_violation(class_name):
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            safe_action = class_name.replace(" ", "_")
                            filename = f"{timestamp}_{safe_action}_{det['confidence']:.2f}.jpg"
                            dest_path = os.path.join(self.violation_dir, filename)
                            os.makedirs(self.violation_dir, exist_ok=True)
                            
                            annotated = self._draw_bboxes(frame, detections)
                            cv2.imwrite(dest_path, annotated)

                            record_id = self.db.insert_violation(
                                action=class_name,
                                image_path=dest_path,
                                confidence=det["confidence"],
                                source="offline"
                            )
                            violations.append({
                                "id": record_id,
                                "action": class_name,
                                "confidence": det["confidence"],
                                "image_path": dest_path
                            })
                            total_violations += 1

                frame_count += 1
        finally:
            cap.release()

        return {
            "success": True,
            "detections": all_detections[:50],
            "violations": violations,
            "violation_count": total_violations,
            "count": total_violations
        }

    async def detect_base64(
        self,
        base64_data: str,
        conf: float = None,
        iou: float = None
    ) -> Dict:
        """
        检测 Base64 编码的图片（用于 WebSocket 流）

        Args:
            base64_data: Base64 编码的图片数据（可包含 data:image/jpeg;base64, 前缀）
            conf: 置信度阈值
            iou: IoU 阈值

        Returns:
            检测结果字典
        """
        conf = conf or settings.default_confidence
        iou = iou or settings.default_iou

        try:
            # 移除 Data URL 前缀
            if "," in base64_data:
                base64_data = base64_data.split(",")[1]

            # Base64 解码
            img_bytes = base64.b64decode(base64_data)
            img_array = np.frombuffer(img_bytes, dtype=np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

            if img is None:
                return {
                    "success": False,
                    "error": "图片解码失败",
                    "detections": [],
                    "count": 0
                }

            # 执行检测
            # 注意：YOLO 需要文件路径或 numpy array
            results = yolo_engine._model(img, conf=conf, iou=iou, verbose=False)
            detections = yolo_engine._parse_results(results)

            # 处理违规
            violations = []
            for det in detections:
                if is_violation(det["class_name"]):
                    violations.append({
                        "action": det["class_name"],
                        "confidence": det["confidence"]
                    })

            return {
                "success": True,
                "detections": detections,
                "violations": violations,
                "violation_count": len(violations),
                "count": len(detections)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "detections": [],
                "count": 0
            }

    # 检测框颜色映射 (BGR)
    CLASS_COLORS = {
        'drowsy': (68, 68, 239),
        'head drop': (247, 85, 168),
        'phone': (22, 151, 249),
        'smoking': (8, 171, 234),
        'distracted': (57, 72, 236),
        'yawn': (11, 158, 245),
        'awake': (94, 197, 34),
    }

    def _draw_bboxes(self, img: np.ndarray, detections: list) -> np.ndarray:
        """在图片上绘制所有检测框"""
        annotated = img.copy()
        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
            class_name = det["class_name"]
            confidence = det["confidence"]
            color = self.CLASS_COLORS.get(class_name, (0, 0, 255))

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            label = f"{class_name} {confidence:.0%}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(annotated, (x1, y1 - th - 8), (x1 + tw + 6, y1), color, -1)
            cv2.putText(annotated, label, (x1 + 3, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        return annotated

    def _save_violation_image(
        self,
        source_path: str,
        action: str,
        confidence: float,
        all_detections: list = None
    ) -> str:
        """
        保存带检测框的违规图片到 violation_records 目录
        """
        os.makedirs(self.violation_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_action = action.replace(" ", "_")
        filename = f"{timestamp}_{safe_action}_{confidence:.2f}.jpg"
        dest_path = os.path.join(self.violation_dir, filename)

        if all_detections:
            # 读取原图并绘制所有检测框
            img = cv2.imread(source_path)
            if img is not None:
                annotated = self._draw_bboxes(img, all_detections)
                cv2.imwrite(dest_path, annotated)
            else:
                shutil.copy(source_path, dest_path)
        else:
            shutil.copy(source_path, dest_path)

        return dest_path


class StreamService:
    """视频流服务（WebSocket 模式）"""

    def __init__(self, db: Database):
        self.db = db
        self.is_running = False
        self.frame_count = 0
        self.detection_count = 0
        self.start_time = None

    def start(self):
        """启动流服务"""
        self.is_running = True
        self.frame_count = 0
        self.detection_count = 0
        self.start_time = time.time()

    def stop(self):
        """停止流服务"""
        self.is_running = False

    def get_status(self) -> Dict:
        """获取流状态"""
        if not self.is_running or self.start_time is None:
            return {
                "status": "idle",
                "fps": 0.0,
                "resolution": "1920x1080",
                "detections_count": 0
            }

        elapsed = time.time() - self.start_time
        fps = self.frame_count / elapsed if elapsed > 0 else 0

        return {
            "status": "running",
            "fps": round(fps, 2),
            "resolution": "1920x1080",
            "detections_count": self.detection_count
        }

    def increment_frame(self):
        """增加帧计数"""
        self.frame_count += 1

    def add_detection(self):
        """增加检测计数"""
        self.detection_count += 1


class StatsService:
    """统计服务"""

    def __init__(self, db: Database):
        self.db = db

    def get_stats(self) -> Dict:
        """获取统计数据"""
        return self.db.get_stats()

    def get_violations(
        self,
        limit: int = 20,
        action: Optional[str] = None,
        source: Optional[str] = None
    ) -> Dict:
        """获取违规记录"""
        records = self.db.get_violations(limit=limit, action=action, source=source)
        return {
            "records": records,
            "total": len(records)
        }

    def get_violation_summary(self) -> Dict:
        """获取违规汇总（按类型统计）"""
        return self.db.get_violation_by_action()
