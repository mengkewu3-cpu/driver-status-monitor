"""
统计 API 路由
提供违规记录查询和统计数据
"""
from fastapi import APIRouter, Query, HTTPException, Depends
from typing import Optional

from api.deps import get_stats_service, get_db
from services.detection_service import StatsService
from models.schemas import StatsResponse, ViolationListResponse, ViolationRecord


router = APIRouter(prefix="/api", tags=["统计"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    获取统计数据

    返回今日、本周、本月的违规数量

    Returns:
        StatsResponse: 统计数据
    """
    service = get_stats_service()
    stats = service.get_stats()

    return StatsResponse(
        today=stats["today"],
        week=stats["week"],
        month=stats["month"],
        total=stats["total"]
    )


@router.get("/stats/daily")
async def get_daily_stats(days: int = Query(default=7, ge=1, le=30, description="天数")):
    """获取每日违规趋势"""
    from api.deps import get_db
    db = get_db()
    return db.get_daily_counts(days=days)


@router.get("/stats/export")
def export_violations(db=Depends(get_db)):
    """导出所有违规记录为 CSV 文件 (带有 Excel 兼容的 BOM)"""
    import io
    import csv
    from fastapi.responses import Response
    
    # Fetch latest 1000 records for export (or all if we want)
    conn = db._get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, timestamp, action, confidence, source, image_path FROM violations ORDER BY id DESC LIMIT 2000")
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(["ID", "时间", "类型", "置信度", "来源", "图片路径"])
    for row in rows:
        confidence_val = row[3]
        source_val = row[4]
        image_path_val = row[5]
        writer.writerow([
            row[0], 
            row[1], 
            row[2], 
            f"{confidence_val:.3f}" if confidence_val is not None else "",
            source_val or "",
            image_path_val or ""
        ])

    csv_data = output.getvalue()
    
    # 同时将文件直接保存到 violation_records 目录
    from config import settings
    export_dir = settings.violation_dir
    import os
    os.makedirs(export_dir, exist_ok=True)
    with open(os.path.join(export_dir, "violations_export.csv"), "wb") as f:
        f.write(csv_data.encode("utf-8-sig"))

    # 用 utf-8-sig (带有 BOM) 编码，解决 Windows Excel 打开中文乱码问题
    headers = {
        'Content-Disposition': 'attachment; filename="violations_export.csv"',
        'Content-Type': 'text/csv; charset=utf-8'
    }
    return Response(content=csv_data.encode("utf-8-sig"), headers=headers)

@router.get("/violations", response_model=ViolationListResponse)
async def get_violations(
    limit: int = Query(default=20, ge=1, le=100, description="返回记录数"),
    action: Optional[str] = Query(default=None, description="按动作类型过滤"),
    source: Optional[str] = Query(default=None, description="按来源过滤: stream/offline")
):
    """
    获取违规记录列表

    Args:
        limit: 返回记录数量 (1-100)
        action: 动作类型过滤（如 drowsy, phone 等）
        source: 来源过滤 (stream=实时监控, offline=离线检测)

    Returns:
        ViolationListResponse: 违规记录列表
    """
    service = get_stats_service()
    result = service.get_violations(limit=limit, action=action, source=source)

    records = [
        ViolationRecord(
            id=r["id"],
            timestamp=r["timestamp"],
            action=r["action"],
            image_path=r.get("image_path"),
            confidence=r.get("confidence"),
            source=r.get("source")
        )
        for r in result["records"]
    ]

    return ViolationListResponse(
        records=records,
        total=result["total"]
    )


@router.get("/violations/{violation_id}", response_model=ViolationRecord)
async def get_violation_detail(violation_id: int):
    """
    获取单条违规记录详情

    Args:
        violation_id: 违规记录 ID

    Returns:
        ViolationRecord: 违规记录详情
    """
    from api.deps import get_db
    db = get_db()
    record = db.get_violation_by_id(violation_id)

    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    return ViolationRecord(
        id=record["id"],
        timestamp=record["timestamp"],
        action=record["action"],
        image_path=record.get("image_path"),
        confidence=record.get("confidence"),
        source=record.get("source")
    )


@router.get("/summary")
async def get_violation_summary():
    """
    获取违规汇总（按类型统计）

    Returns:
        各动作类型的违规数量统计
    """
    service = get_stats_service()
    return service.get_violation_summary()


@router.delete("/violations/{violation_id}")
async def delete_violation(violation_id: int):
    """
    删除违规记录

    Args:
        violation_id: 违规记录 ID

    Returns:
        删除结果
    """
    from api.deps import get_db
    db = get_db()

    deleted = db.delete_violation(violation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="记录不存在或删除失败")

    return {"success": True, "message": f"记录 {violation_id} 已删除"}


@router.post("/clear")
async def clear_all_violations():
    """
    清空所有违规记录（危险操作）

    Returns:
        清空结果
    """
    from api.deps import get_db
    db = get_db()

    count = db.clear_all_violations()
    return {
        "success": True,
        "message": f"已清空 {count} 条违规记录",
        "deleted_count": count
    }
