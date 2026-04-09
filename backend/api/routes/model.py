"""
模型配置 API 路由
提供模型参数配置、热重载等功能
"""
from fastapi import APIRouter, HTTPException
import torch

from core.yolo_engine import yolo_engine
from config import settings, get_violation_classes
from models.schemas import (
    ModelConfigResponse,
    ModelReloadResponse,
    ModelConfigRequest
)


router = APIRouter(prefix="/api/model", tags=["模型"])


@router.get("/config", response_model=ModelConfigResponse)
async def get_model_config():
    """
    获取模型当前配置

    Returns:
        ModelConfigResponse: 模型配置信息
    """
    device = "cuda" if torch.cuda.is_available() else "cpu"

    return ModelConfigResponse(
        confidence=settings.default_confidence,
        iou=settings.default_iou,
        model_name=yolo_engine.model_name or settings.model_path,
        device=device,
        is_loaded=yolo_engine.is_loaded,
        violation_classes=get_violation_classes()
    )


@router.post("/config", response_model=ModelConfigResponse)
async def update_model_config(config: ModelConfigRequest):
    """
    更新模型参数配置

    Args:
        confidence: 置信度阈值 (0.0-1.0)
        iou: IoU 阈值 (0.0-1.0)

    Returns:
        更新后的配置
    """
    # 更新全局配置
    settings.default_confidence = config.confidence
    settings.default_iou = config.iou

    device = "cuda" if torch.cuda.is_available() else "cpu"

    return ModelConfigResponse(
        confidence=config.confidence,
        iou=config.iou,
        model_name=yolo_engine.model_name or settings.model_path,
        device=device,
        is_loaded=yolo_engine.is_loaded,
        violation_classes=get_violation_classes()
    )


@router.post("/reload", response_model=ModelReloadResponse)
async def reload_model(model_path: str = None, device: str = "auto"):
    """
    热重载 YOLO 模型

    用于在不重启服务的情况下切换模型

    Args:
        model_path: 模型文件路径（可选，默认使用配置中的路径）
        device: 设备类型 (auto/cuda/cpu)

    Returns:
        ModelReloadResponse: 重载结果
    """
    if model_path is None:
        model_path = settings.model_path

    # 执行热重载
    success = yolo_engine.reload_model(model_path, device)

    if not success:
        raise HTTPException(status_code=500, detail="模型加载失败")

    device_used = yolo_engine.device or device

    return ModelReloadResponse(
        success=True,
        model_path=model_path,
        device=device_used,
        message=f"模型 {model_path} 加载成功"
    )


@router.get("/info")
async def get_model_info():
    """
    获取模型详细信息

    Returns:
        模型详细信息
    """
    if not yolo_engine.is_loaded:
        return {
            "loaded": False,
            "message": "模型未加载"
        }

    return {
        "loaded": True,
        "model_path": yolo_engine.model_name,
        "device": yolo_engine.device,
        "model_info": yolo_engine.model_info
    }


@router.get("/health")
async def model_health_check():
    """
    模型健康检查

    Returns:
        模型状态信息
    """
    device = "cuda" if torch.cuda.is_available() else "cpu"

    return {
        "status": "healthy" if yolo_engine.is_loaded else "unhealthy",
        "model_loaded": yolo_engine.is_loaded,
        "model_name": yolo_engine.model_name,
        "device": device,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0
    }
