"""
Driver Status System - 统一启动入口
使用 FastAPI 提供 REST API + WebSocket 服务
"""
import sys
import os

# 添加项目路径，确保模块导入正确
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from core.yolo_engine import yolo_engine

# ============ 创建 FastAPI 应用 ============

app = FastAPI(
    title="Driver Status System API",
    description="基于 YOLOv8-CBAM 的驾驶员状态监控系统",
    version="1.0.0"
)

# ============ CORS 配置 ============

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ 挂载路由 ============

from api.routes.detect import router as detect_router
from api.routes.stats import router as stats_router
from api.routes.model import router as model_router
from api.routes.stream import router as stream_router

app.include_router(detect_router)
app.include_router(stats_router)
app.include_router(model_router)
app.include_router(stream_router)

# ============ 静态文件（违规图片） ============

# 确保违规记录目录存在
os.makedirs(settings.violation_dir, exist_ok=True)

app.mount(
    "/violation_records",
    StaticFiles(directory=settings.violation_dir),
    name="violation_records"
)

# ============ 根路由 ============

@app.get("/")
async def root():
    return {
        "message": "Driver Status System API",
        "version": "1.0.0",
        "docs": "/docs"
    }

# ============ 启动事件 ============

@app.on_event("startup")
async def startup():
    """启动时加载 YOLO 模型"""
    print("🚀 启动 Driver Status System 后端服务...")
    print(f"📁 数据库路径: {settings.db_path}")
    print(f"📁 违规图片目录: {settings.violation_dir}")

    # 加载 YOLO 模型
    model_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        settings.model_path
    )
    if os.path.exists(model_path):
        yolo_engine.load_model(model_path)
    else:
        print(f"⚠️ 模型文件不存在: {model_path}，将在首次检测时加载")

    print(f"📖 API 文档: http://localhost:{settings.port}/docs")

# ============ 启动命令 ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)
