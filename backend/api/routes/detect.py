"""
检测 API 路由
处理离线图片/视频检测请求
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional

from api.deps import get_detection_service
from services.detection_service import DetectionService
from models.schemas import DetectResponse, BatchDetectResponse
from config import settings


router = APIRouter(prefix="/api/detect", tags=["检测"])


@router.post("", response_model=DetectResponse)
async def detect_image(
    file: UploadFile = File(..., description="上传图片文件"),
    conf: Optional[float] = Form(default=settings.default_confidence, description="置信度阈值"),
    iou: Optional[float] = Form(default=settings.default_iou, description="IoU 阈值")
) -> DetectResponse:
    """
    上传图片进行离线检测

    - 接收前端上传的图片文件
    - 调用 YOLO 引擎进行目标检测
    - 匹配违规类别，保存违规记录

    Args:
        file: 上传的图片文件
        conf: 置信度阈值 (0.0-1.0)
        iou: IoU 阈值 (0.0-1.0)

    Returns:
        DetectResponse: 检测结果
    """
    # 验证文件类型
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只支持图片文件")

    # 读取文件内容
    content = await file.read()

    # 验证文件大小
    if len(content) > settings.max_image_size:
        raise HTTPException(status_code=400, detail=f"文件大小超过 {settings.max_image_size / 1024 / 1024}MB 限制")

    # 执行检测
    service = get_detection_service()
    result = await service.detect_image(content, conf=conf, iou=iou)

    if not result.get("success", False):
        raise HTTPException(status_code=500, detail=result.get("error", "检测失败"))

    return DetectResponse(
        success=True,
        detections=result.get("detections", []),
        count=result.get("count", 0),
        message=f"检测到 {result.get('violation_count', 0)} 个违规"
    )

@router.post("/video", response_model=DetectResponse)
async def detect_video_endpoint(
    file: UploadFile = File(..., description="上传视频文件"),
    conf: Optional[float] = Form(default=settings.default_confidence, description="置信度阈值"),
    iou: Optional[float] = Form(default=settings.default_iou, description="IoU 阈值")
) -> DetectResponse:
    import os, uuid, aiofiles
    # 验证文件类型
    if file.content_type and not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="只支持视频文件")
        
    temp_filename = f"temp_video_{uuid.uuid4()}.mp4"
    temp_path = os.path.join(settings.temp_dir, temp_filename)
    os.makedirs(settings.temp_dir, exist_ok=True)
    
    try:
        # 保存视频文件，边读边写以防撑爆内存
        async with aiofiles.open(temp_path, 'wb') as out_file:
            while content := await file.read(1024 * 1024 * 10):  # 10MB chunk
                await out_file.write(content)

        file_size = os.path.getsize(temp_path)
        if file_size > settings.max_video_size:
            raise HTTPException(status_code=400, detail=f"文件大小超过限制")

        service = get_detection_service()
        result = await service.detect_video(temp_path, conf=conf, iou=iou)
        
        if not result.get("success", False):
            raise HTTPException(status_code=500, detail=result.get("error", "视频处理失败"))

        return DetectResponse(
            success=True,
            detections=result.get("detections", []),
            count=result.get("count", 0),
            message=f"检测到 {result.get('violation_count', 0)} 个违规"
        )
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass



@router.post("/batch", response_model=BatchDetectResponse)
async def detect_batch(
    files: list[UploadFile] = File(..., description="批量上传图片文件"),
    conf: Optional[float] = Form(default=settings.default_confidence),
    iou: Optional[float] = Form(default=settings.default_iou)
) -> BatchDetectResponse:
    """
    批量检测多张图片

    Args:
        files: 图片文件列表
        conf: 置信度阈值
        iou: IoU 阈值

    Returns:
        BatchDetectResponse: 批量检测结果
    """
    service = get_detection_service()
    results = []
    total_detections = 0

    for file in files:
        content = await file.read()
        result = await service.detect_image(content, conf=conf, iou=iou)

        results.append(DetectResponse(
            success=result.get("success", False),
            detections=result.get("detections", []),
            count=result.get("count", 0),
            image_path=file.filename
        ))
        total_detections += result.get("count", 0)

    return BatchDetectResponse(
        success=True,
        total_files=len(files),
        total_detections=total_detections,
        results=results
    )


@router.get("/classes")
async def get_detection_classes():
    """获取检测类别列表"""
    from config import settings
    return {
        "classes": settings.violation_classes,
        "all_available": list(yolo_engine.class_names.values()) if yolo_engine.is_loaded else []
    }


# 导入 yolo_engine 用于获取类别
from core.yolo_engine import yolo_engine
