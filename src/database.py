"""Database factory và SQLite backend cho rules/history."""

from contextlib import closing
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from src.config import HISTORY_DB, RULES_DB


class SQLiteDB:
    """SQLite wrapper cho rules và recommendations history."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @property
    def _is_rules_db(self) -> bool:
        return self.db_path.name == "rules.db"

    def _init_schema(self) -> None:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("PRAGMA encoding = 'UTF-8'")

            if self._is_rules_db:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS rules (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        description TEXT,
                        conditions TEXT NOT NULL,
                        logic TEXT DEFAULT 'AND',
                        action_type TEXT NOT NULL,
                        target_major TEXT NOT NULL,
                        weight REAL NOT NULL,
                        active INTEGER DEFAULT 1,
                        rule_family TEXT DEFAULT '',
                        validation_support INTEGER,
                        validation_precision REAL,
                        validation_lift REAL,
                        test_support INTEGER,
                        test_precision REAL,
                        precision_gap REAL,
                        quality_passed INTEGER DEFAULT 0,
                        quality_score REAL,
                        ruleset_version TEXT,
                        priority INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_rules_target_major ON rules(target_major)"
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_rules_active ON rules(active)"
                )
                self._migrate_rules_schema(conn)
            else:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS recommendations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        student_id TEXT,
                        scores TEXT NOT NULL,
                        recommended_major TEXT NOT NULL,
                        confidence REAL,
                        ranking TEXT,
                        fired_rules TEXT,
                        explanations TEXT
                    )
                    """
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_recommendations_student ON recommendations(student_id)"
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_recommendations_major ON recommendations(recommended_major)"
                )

            conn.commit()

    @staticmethod
    def _migrate_rules_schema(conn: sqlite3.Connection) -> None:
        """Bổ sung metadata chất lượng cho database cũ."""
        existing = {
            row[1] for row in conn.execute("PRAGMA table_info(rules)").fetchall()
        }
        columns = {
            "rule_family": "TEXT DEFAULT ''",
            "validation_support": "INTEGER",
            "validation_precision": "REAL",
            "validation_lift": "REAL",
            "test_support": "INTEGER",
            "test_precision": "REAL",
            "precision_gap": "REAL",
            "quality_passed": "INTEGER DEFAULT 0",
            "quality_score": "REAL",
            "ruleset_version": "TEXT",
            "priority": "INTEGER DEFAULT 0",
        }
        for name, definition in columns.items():
            if name not in existing:
                conn.execute(f"ALTER TABLE rules ADD COLUMN {name} {definition}")

    def insert(self, doc: dict) -> int:
        with closing(sqlite3.connect(self.db_path)) as conn:
            if self._is_rules_db:
                cursor = conn.execute(
                    """
                    INSERT INTO rules
                    (name, description, conditions, logic, action_type, target_major,
                     weight, active, rule_family, validation_support,
                     validation_precision, validation_lift, test_support,
                     test_precision, precision_gap, quality_passed, quality_score,
                     ruleset_version, priority)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        doc.get("name"),
                        doc.get("description"),
                        json.dumps(doc.get("conditions")),
                        doc.get("logic", "AND"),
                        doc.get("action_type"),
                        doc.get("target_major"),
                        doc.get("weight"),
                        1 if doc.get("active", True) else 0,
                        doc.get("rule_family", ""),
                        doc.get("validation_support"),
                        doc.get("validation_precision"),
                        doc.get("validation_lift"),
                        doc.get("test_support"),
                        doc.get("test_precision"),
                        doc.get("precision_gap"),
                        1 if doc.get("quality_passed", False) else 0,
                        doc.get("quality_score"),
                        doc.get("ruleset_version"),
                        doc.get("priority", 0),
                    ),
                )
            else:
                cursor = conn.execute(
                    """
                    INSERT INTO recommendations
                    (student_id, scores, recommended_major, confidence, ranking, fired_rules, explanations)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        doc.get("student_id"),
                        json.dumps(doc.get("scores"), ensure_ascii=False),
                        doc.get("recommended_major"),
                        doc.get("confidence"),
                        json.dumps(doc.get("ranking"), ensure_ascii=False),
                        json.dumps(doc.get("fired_rules"), ensure_ascii=False),
                        json.dumps(doc.get("explanations"), ensure_ascii=False),
                    ),
                )

            conn.commit()
            return cursor.lastrowid

    def all(self, limit: int | None = None) -> list[dict]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row

            if self._is_rules_db:
                query = "SELECT * FROM rules ORDER BY id"
            else:
                query = "SELECT * FROM recommendations ORDER BY timestamp DESC"
                if limit is not None:
                    query += f" LIMIT {int(limit)}"

            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, doc_id: int) -> dict | None:
        table = self._table_name()
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (doc_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update(self, doc_id: int, updates: dict) -> None:
        allowed = {
            "name",
            "description",
            "conditions",
            "logic",
            "action_type",
            "target_major",
            "weight",
            "active",
            "rule_family",
            "validation_support",
            "validation_precision",
            "validation_lift",
            "test_support",
            "test_precision",
            "precision_gap",
            "quality_passed",
            "quality_score",
            "ruleset_version",
            "priority",
        }
        unknown = set(updates) - allowed
        if unknown:
            raise ValueError(f"Không được cập nhật các cột: {', '.join(sorted(unknown))}")
        if not updates:
            return

        updates = dict(updates)
        with closing(sqlite3.connect(self.db_path)) as conn:
            if self._is_rules_db:
                if "conditions" in updates and isinstance(updates["conditions"], (list, dict)):
                    updates["conditions"] = json.dumps(updates["conditions"])
                if "active" in updates and isinstance(updates["active"], bool):
                    updates["active"] = 1 if updates["active"] else 0
                set_clause = ", ".join(f"{k} = ?" for k in updates)
                values = list(updates.values()) + [doc_id]
                conn.execute(
                    f"UPDATE rules SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    values,
                )
            conn.commit()

    def remove(self, doc_id: int) -> None:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(f"DELETE FROM {self._table_name()} WHERE id = ?", (doc_id,))
            conn.commit()

    def truncate(self) -> None:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(f"DELETE FROM {self._table_name()}")
            conn.commit()

    def replace_rules(self, rules: list[dict]) -> None:
        """Thay toàn bộ tập luật trong một transaction nguyên tử."""
        if not self._is_rules_db:
            raise ValueError("replace_rules chỉ dùng cho rules database")

        rows = [
            (
                rule.get("name"),
                rule.get("description"),
                json.dumps(rule.get("conditions")),
                rule.get("logic", "AND"),
                rule.get("action_type"),
                rule.get("target_major"),
                rule.get("weight"),
                1 if rule.get("active", True) else 0,
                rule.get("rule_family", ""),
                rule.get("validation_support"),
                rule.get("validation_precision"),
                rule.get("validation_lift"),
                rule.get("test_support"),
                rule.get("test_precision"),
                rule.get("precision_gap"),
                1 if rule.get("quality_passed", False) else 0,
                rule.get("quality_score"),
                rule.get("ruleset_version"),
                rule.get("priority", 0),
            )
            for rule in rules
        ]
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                conn.execute("DELETE FROM rules")
                conn.executemany(
                    """
                    INSERT INTO rules
                    (name, description, conditions, logic, action_type,
                     target_major, weight, active, rule_family, validation_support,
                     validation_precision, validation_lift, test_support,
                     test_precision, precision_gap, quality_passed, quality_score,
                     ruleset_version, priority)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows,
                )

    def search(self, **kwargs) -> list[dict]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row

            if self._is_rules_db and "target_major" in kwargs:
                cursor = conn.execute(
                    "SELECT * FROM rules WHERE target_major = ? AND active = 1",
                    (kwargs["target_major"],),
                )
            else:
                cursor = conn.execute(f"SELECT * FROM {self._table_name()}")

            return [dict(row) for row in cursor.fetchall()]

    def count(self) -> int:
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.execute(f"SELECT COUNT(*) FROM {self._table_name()}")
            return cursor.fetchone()[0]

    def _table_name(self) -> str:
        return "rules" if self._is_rules_db else "recommendations"


def get_database_url() -> str:
    """Đọc URL từ môi trường hoặc Streamlit Secrets khi ứng dụng đang chạy."""
    value = os.environ.get("DATABASE_URL", "").strip()
    if value:
        return value
    try:
        import streamlit as st
        from streamlit.errors import StreamlitSecretNotFoundError

        return str(st.secrets.get("DATABASE_URL", "")).strip()
    except (ImportError, StreamlitSecretNotFoundError):
        return ""


def open_db(path: Path | None = None, *, rules: bool = True) -> Any:
    """Dùng Supabase PostgreSQL khi có DATABASE_URL, ngược lại dùng SQLite."""
    database_url = get_database_url() if path is None else ""
    if database_url:
        from src.postgres_database import PostgresDB

        return PostgresDB(database_url, rules=rules)

    sqlite_path = path or (RULES_DB if rules else HISTORY_DB)
    return SQLiteDB(sqlite_path)
