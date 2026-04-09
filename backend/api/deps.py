"""
依赖注入模块
提供 FastAPI 依赖项
"""
from typing import Generator

from models.database import Database
from services.detection_service import DetectionService, StreamService, StatsService
from config import settings


# 全局数据库实例（单例）
_db_instance: Database = None


def get_db() -> Database:
    """
    获取数据库实例（单例）

    Returns:
        Database: 数据库实例
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(settings.db_path)
    return _db_instance


def get_detection_service() -> DetectionService:
    """
    获取检测服务实例

    Returns:
        DetectionService: 检测服务实例
    """
    db = get_db()
    return DetectionService(db)


def get_stream_service() -> StreamService:
    """
    获取视频流服务实例

    Returns:
        StreamService: 流服务实例
    """
    db = get_db()
    return StreamService(db)


def get_stats_service() -> StatsService:
    """
    获取统计服务实例

    Returns:
        StatsService: 统计服务实例
    """
    db = get_db()
    return StatsService(db)
