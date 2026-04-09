"""
数据库模块
提供 SQLite 数据库的连接和操作
"""
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)


class Database:
    """
    SQLite 数据库工具类
    """

    def __init__(self, db_path: str):
        """
        初始化数据库

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self._init_db()
        logger.info(f"数据库初始化完成: {db_path}")

    def _init_db(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建违规记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                image_path TEXT,
                confidence REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建检测记录表（用于统计）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                class_name TEXT NOT NULL,
                confidence REAL,
                source TEXT DEFAULT 'offline',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

        # 迁移：为已有数据库添加 source 列
        try:
            cursor.execute("ALTER TABLE violations ADD COLUMN source TEXT DEFAULT 'offline'")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # 列已存在

        conn.close()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # ==================== 违规记录操作 ====================

    def insert_violation(
        self,
        action: str,
        image_path: Optional[str] = None,
        confidence: Optional[float] = None,
        source: str = "offline"
    ) -> int:
        """
        插入违规记录

        Args:
            action: 违规动作（如 drowsy, head drop 等）
            image_path: 图片路径
            confidence: 置信度

        Returns:
            int: 新记录的 ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        timestamp = datetime.now().isoformat()
        cursor.execute(
            """INSERT INTO violations (timestamp, action, image_path, confidence, source)
               VALUES (?, ?, ?, ?, ?)""",
            (timestamp, action, image_path, confidence, source)
        )

        record_id = cursor.lastrowid
        conn.commit()
        conn.close()

        logger.info(f"违规记录已保存: {action}, 置信度: {confidence}")
        return record_id

    def get_violations(
        self,
        limit: int = 20,
        offset: int = 0,
        action: Optional[str] = None,
        source: Optional[str] = None
    ) -> List[Dict]:
        """
        获取违规记录列表

        Args:
            limit: 返回数量限制
            offset: 偏移量
            action: 按动作类型过滤

        Returns:
            违规记录列表
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        conditions = []
        params: list = []
        if action:
            conditions.append("action = ?")
            params.append(action)
        if source:
            conditions.append("source = ?")
            params.append(source)

        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        params.extend([limit, offset])

        cursor.execute(
            f"""SELECT id, timestamp, action, image_path, confidence, source
               FROM violations
               {where}
               ORDER BY timestamp DESC
               LIMIT ? OFFSET ?""",
            params
        )

        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return records

    def get_violation_by_id(self, violation_id: int) -> Optional[Dict]:
        """根据 ID 获取单条违规记录"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM violations WHERE id = ?",
            (violation_id,)
        )
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def delete_violation(self, violation_id: int) -> bool:
        """删除违规记录"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM violations WHERE id = ?", (violation_id,))
        deleted = cursor.rowcount > 0

        conn.commit()
        conn.close()
        return deleted

    # ==================== 统计数据操作 ====================

    def get_stats(self) -> Dict[str, int]:
        """
        获取统计数据

        Returns:
            包含 today/week/month/total 的字典
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        today = datetime.now().strftime("%Y-%m-%d")

        # 今日统计
        cursor.execute(
            "SELECT COUNT(*) FROM violations WHERE date(timestamp) = ? AND source = 'stream'",
            (today,)
        )
        today_count = cursor.fetchone()[0]

        # 本周统计
        cursor.execute(
            "SELECT COUNT(*) FROM violations WHERE date(timestamp) >= date('now', '-7 days') AND source = 'stream'"
        )
        week_count = cursor.fetchone()[0]

        # 本月统计
        cursor.execute(
            "SELECT COUNT(*) FROM violations WHERE date(timestamp) >= date('now', '-30 days') AND source = 'stream'"
        )
        month_count = cursor.fetchone()[0]

        # 总计
        cursor.execute("SELECT COUNT(*) FROM violations WHERE source = 'stream'")
        total_count = cursor.fetchone()[0]

        conn.close()

        return {
            "today": today_count,
            "week": week_count,
            "month": month_count,
            "total": total_count
        }

    def get_daily_counts(self, days: int = 7) -> List[Dict]:
        """获取最近 N 天每日违规数"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT date(timestamp) as day, COUNT(*) as count
            FROM violations
            WHERE date(timestamp) >= date('now', ?) AND source = 'stream'
            GROUP BY date(timestamp)
            ORDER BY day ASC
        """, (f'-{days} days',))
        result = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()

        # 补齐空白天数
        from datetime import datetime, timedelta
        output = []
        for i in range(days, 0, -1):
            d = (datetime.now() - timedelta(days=i-1)).strftime("%Y-%m-%d")
            output.append({"date": d, "count": result.get(d, 0)})
        return output

    def get_violation_by_action(self) -> Dict[str, int]:
        """按动作类型统计违规次数"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT action, COUNT(*) as count
            FROM violations
            WHERE source = 'stream'
            GROUP BY action
            ORDER BY count DESC
        """)

        result = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        return result

    # ==================== 检测记录操作 ====================

    def insert_detection(
        self,
        class_name: str,
        confidence: float,
        source: str = "offline"
    ) -> int:
        """插入检测记录"""
        conn = self._get_connection()
        cursor = conn.cursor()

        timestamp = datetime.now().isoformat()
        cursor.execute(
            """INSERT INTO detections (timestamp, class_name, confidence, source)
               VALUES (?, ?, ?, ?)""",
            (timestamp, class_name, confidence, source)
        )

        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id

    def get_detection_count(self, source: Optional[str] = None) -> int:
        """获取检测次数统计"""
        conn = self._get_connection()
        cursor = conn.cursor()

        if source:
            cursor.execute(
                "SELECT COUNT(*) FROM detections WHERE source = ?",
                (source,)
            )
        else:
            cursor.execute("SELECT COUNT(*) FROM detections")

        count = cursor.fetchone()[0]
        conn.close()
        return count

    # ==================== 工具方法 ====================

    def clear_all_violations(self) -> int:
        """清空所有违规记录（谨慎使用）"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM violations")
        deleted = cursor.rowcount

        conn.commit()
        conn.close()
        return deleted

    def get_db_info(self) -> Dict:
        """获取数据库信息"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM violations")
        violation_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM detections")
        detection_count = cursor.fetchone()[0]

        conn.close()

        return {
            "db_path": self.db_path,
            "file_exists": os.path.exists(self.db_path),
            "violation_count": violation_count,
            "detection_count": detection_count
        }
