"""
YOLO 引擎单例模块
提供模型加载、推理、热更新功能
"""
from ultralytics import YOLO
import torch
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class YOLOEngine:
    """
    YOLO 单例引擎
    采用单例模式，确保模型只加载一次
    """

    _instance: Optional['YOLOEngine'] = None
    _model: Optional[Any] = None
    _model_path: Optional[str] = None
    _device: Optional[str] = None
    _is_loaded: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            logger.info("YOLOEngine 单例已创建")
        return cls._instance

    def load_model(self, model_path: str, device: str = "auto") -> bool:
        """
        加载 YOLO 模型

        Args:
            model_path: 模型文件路径（如 yolo26n.pt）
            device: 设备类型，"auto"/"cuda"/"cpu"

        Returns:
            bool: 加载是否成功
        """
        try:
            # 如果device为auto，根据硬件自动选择
            if device == "auto":
                device = "cuda" if torch.cuda.is_available() else "cpu"

            # 加载模型
            self._model = YOLO(model_path)
            self._model.to(device)

            # 保存配置
            self._model_path = model_path
            self._device = device
            self._is_loaded = True

            logger.info(f"YOLO 模型加载成功: {model_path}, 设备: {device}")
            print(f"✅ YOLO 模型加载完成 | 模型: {model_path} | 设备: {device}")
            return True

        except Exception as e:
            logger.error(f"YOLO 模型加载失败: {e}")
            self._is_loaded = False
            return False

    def detect(self, image_source, conf: float = 0.45, iou: float = 0.5) -> List[Dict]:
        """
        执行目标检测

        Args:
            image_source: 图片路径、URL、numpy array 或 bytes
            conf: 置信度阈值
            iou: IoU 阈值

        Returns:
            List[Dict]: 检测结果列表
        """
        if not self._is_loaded or self._model is None:
            logger.warning("模型未加载，返回空结果")
            return []

        try:
            results = self._model(
                image_source,
                conf=conf,
                iou=iou,
                verbose=False
            )
            return self._parse_results(results)

        except Exception as e:
            logger.error(f"检测失败: {e}")
            return []

    def _parse_results(self, results) -> List[Dict]:
        """
        解析 YOLO 检测结果

        Args:
            results: YOLO 原始结果

        Returns:
            标准化后的检测结果列表
        """
        detections = []

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                cls_id = int(box.cls[0])
                detections.append({
                    "class_id": cls_id,
                    "class_name": result.names[cls_id],
                    "confidence": float(box.conf[0]),
                    "bbox": box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                })

        return detections

    def reload_model(self, model_path: str, device: str = "auto") -> bool:
        """
        热重载模型

        Args:
            model_path: 新模型路径
            device: 设备类型

        Returns:
            bool: 重载是否成功
        """
        logger.info(f"开始热重载模型: {model_path}")
        return self.load_model(model_path, device)

    @property
    def is_loaded(self) -> bool:
        """模型是否已加载"""
        return self._is_loaded

    @property
    def model_name(self) -> str:
        """当前模型名称"""
        return self._model_path

    @property
    def device(self) -> str:
        """当前使用设备"""
        return self._device

    @property
    def model_info(self) -> Dict:
        """模型信息"""
        return {
            "is_loaded": self._is_loaded,
            "model_path": self._model_path,
            "device": self._device
        }

    @property
    def class_names(self) -> Dict:
        """模型类别名称映射"""
        if self._is_loaded and self._model is not None:
            return self._model.names
        return {}


# 全局单例实例
yolo_engine = YOLOEngine()
