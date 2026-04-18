"""
全局配置模块
使用 pydantic-settings 管理配置
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """应用全局配置"""

    # ===== 模型配置 =====
    model_path: str = "dms_yolov8_cbam_7class2/weights/best.pt"  # 训练好的YOLOv8-CBAM模型 (7类)
    default_confidence: float = 0.55
    default_iou: float = 0.4

    # ===== 违规类别配置 =====
    # 检测到以下类别时视为违规，记录到数据库
    # 7类模型: awake, distracted, fatigue, drinking, phone, smoking, yawn
    violation_classes: List[str] = [
        "fatigue",
        "phone",
        "smoking",
        "distracted",
        "yawn",
        "drinking"
    ]

    # ===== 服务配置 =====
    host: str = "0.0.0.0"
    port: int = 8000

    # ===== CORS 配置 =====
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175"
    ]

    # ===== 路径配置 =====
    # 使用绝对路径，确保无论从哪个目录启动都指向同一位置
    _base_dir: str = os.path.dirname(os.path.abspath(__file__))
    violation_dir: str = os.path.join(_base_dir, "violation_records")
    db_path: str = os.path.join(_base_dir, "dms_records.db")
    temp_dir: str = os.path.join(_base_dir, "temp")

    # ===== 检测配置 =====
    max_image_size: int = 10 * 1024 * 1024  # 10MB
    allowed_image_types: List[str] = ["jpg", "jpeg", "png", "bmp"]
    max_video_size: int = 200 * 1024 * 1024 # 200MB
    allowed_video_types: List[str] = ["mp4", "avi", "mov", "mkv"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局配置实例
settings = Settings()


def get_violation_classes() -> List[str]:
    """获取违规类别列表"""
    return settings.violation_classes


def is_violation(class_name: str) -> bool:
    """判断是否为违规类别"""
    return class_name in settings.violation_classes
