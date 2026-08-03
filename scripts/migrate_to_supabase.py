"""Chuyển rules và recommendations từ SQLite sang Supabase PostgreSQL."""

import argparse

import _bootstrap  # noqa: F401

from src.config import HISTORY_DB, RULES_DB
from src.database import SQLiteDB, get_database_url
from src.postgres_database import PostgresDB


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Thực hiện migrate; mặc định chỉ kiểm tra và in số lượng",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Xóa dữ liệu đích trước khi migrate (chỉ dùng khi chủ động ghi đè)",
    )
    args = parser.parse_args()

    database_url = get_database_url()
    if not database_url:
        raise RuntimeError(
            "Chưa có DATABASE_URL. Hãy đặt biến môi trường hoặc Streamlit Secret."
        )

    local_rules = SQLiteDB(RULES_DB).all()
    local_history = SQLiteDB(HISTORY_DB).all()
    remote_rules = PostgresDB(database_url, rules=True)
    remote_history = PostgresDB(database_url, rules=False)

    print(
        f"SQLite: rules={len(local_rules)}, recommendations={len(local_history)}"
    )
    print(
        f"Supabase hiện tại: rules={remote_rules.count()}, "
        f"recommendations={remote_history.count()}"
    )

    if not args.apply:
        print("Dry-run hoàn tất. Thêm --apply để migrate.")
        return

    if (remote_rules.count() or remote_history.count()) and not args.replace:
        raise RuntimeError(
            "Supabase đã có dữ liệu. Dùng --replace nếu chắc chắn muốn ghi đè."
        )

    if args.replace:
        remote_rules.truncate()
        remote_history.truncate()

    for rule in local_rules:
        remote_rules.insert(rule)
    for recommendation in reversed(local_history):
        remote_history.insert(recommendation)

    remote_rules.sync_identity()
    remote_history.sync_identity()
    print(
        f"Migrate hoàn tất: rules={remote_rules.count()}, "
        f"recommendations={remote_history.count()}"
    )


if __name__ == "__main__":
    main()
