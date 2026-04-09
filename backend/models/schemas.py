"""
Pydantic 数据模型定义
用于请求/响应的数据验证和序列化
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== 请求模型 ====================

class DetectRequest(BaseModel):
    """检测请求（可选参数）"""
    conf: float = Field(default=0.45, ge=0.0, le=1.0, description="置信度阈值")
    iou: float = Field(default=0.5, ge=0.0, le=1.0, description="IoU 阈值")


class ModelConfigRequest(BaseModel):
    """模型配置更新请求"""
    confidence: float = Field(..., ge=0.0, le=1.0)
    iou: float = Field(..., ge=0.0, le=1.0)


class ModelReloadRequest(BaseModel):
    """模型热重载请求"""
    model_path: str = Field(..., description="模型文件路径")
    device: str = Field(default="auto", description="设备类型: auto/cuda/cpu")


class StreamStartRequest(BaseModel):
    """视频流启动请求"""
    conf: float = Field(default=0.45, ge=0.0, le=1.0)
    iou: float = Field(default=0.5, ge=0.0, le=1.0)


# ==================== 响应模型 ====================

class BoundingBox(BaseModel):
    """边界框"""
    x1: float
    y1: float
    x2: float
    y2: float


class DetectionResult(BaseModel):
    """单条检测结果"""
    class_id: int
    class_name: str
    confidence: float
    bbox: List[float] = Field(description="[x1, y1, x2, y2]")


class DetectResponse(BaseModel):
    """检测响应"""
    success: bool
    detections: List[DetectionResult] = Field(default_factory=list)
    count: int = Field(description="检测到目标数量")
    image_path: Optional[str] = None
    message: Optional[str] = None


class BatchDetectResponse(BaseModel):
    """批量检测响应"""
    success: bool
    total_files: int
    total_detections: int
    results: List[DetectResponse]


class StatsResponse(BaseModel):
    """统计数据响应"""
    today: int = Field(description="今日违规数")
    week: int = Field(description="本周违规数")
    month: int = Field(description="本月违规数")
    total: int = Field(description="总违规数")


class ViolationRecord(BaseModel):
    """违规记录"""
    id: int
    timestamp: str
    action: str
    image_path: Optional[str] = None
    confidence: Optional[float] = None
    source: Optional[str] = None


class ViolationListResponse(BaseModel):
    """违规记录列表响应"""
    records: List[ViolationRecord]
    total: int


class ModelConfigResponse(BaseModel):
    """模型配置响应"""
    confidence: float
    iou: float
    model_name: Optional[str] = None
    device: str
    is_loaded: bool
    violation_classes: List[str]


class ModelReloadResponse(BaseModel):
    """模型热重载响应"""
    success: bool
    model_path: str
    device: str
    message: str


class StreamStatusResponse(BaseModel):
    """视频流状态响应"""
    status: str  # idle/running/error
    fps: float = 0.0
    resolution: str = "1920x1080"
    detections_count: int = 0


class StreamStartResponse(BaseModel):
    """视频流启动响应"""
    success: bool
    status: str
    message: Optional[str] = None


class StreamStopResponse(BaseModel):
    """视频流停止响应"""
    success: bool
    status: str


class WebSocketFrameRequest(BaseModel):
    """WebSocket 帧请求（Base64 编码的图片）"""
    frame: str = Field(..., description="Base64 编码的图片数据")
    timestamp: Optional[str] = None


class WebSocketFrameResponse(BaseModel):
    """WebSocket 帧响应"""
    detections: List[DetectionResult] = Field(default_factory=list)
    count: int = 0
    processing_time: float = 0.0
    timestamp: Optional[str] = None


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    model_loaded: bool
    model_name: Optional[str]
    device: str
    timestamp: str


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str
    detail: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
