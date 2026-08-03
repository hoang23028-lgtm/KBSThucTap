from pathlib import Path
from unittest.mock import patch

from src.database import SQLiteDB, get_database_url, open_db
from src.postgres_database import _json_value


def test_database_url_prefers_environment():
    with patch.dict("os.environ", {"DATABASE_URL": "postgresql://example"}):
        assert get_database_url() == "postgresql://example"


def test_explicit_path_keeps_sqlite_for_tests(tmp_path: Path):
    path = tmp_path / "rules.db"
    with patch.dict("os.environ", {"DATABASE_URL": "postgresql://example"}):
        database = open_db(path, rules=True)

    assert isinstance(database, SQLiteDB)
    assert database.db_path == path


def test_json_value_handles_sqlite_and_native_values():
    conditions = [{"course": "Calculus", "operator": ">=", "value": 80}]

    assert _json_value(conditions) == conditions
    assert _json_value('[{"course": "Calculus"}]') == [{"course": "Calculus"}]
    assert _json_value('"[{\\"course\\": \\"Calculus\\"}]"') == [
        {"course": "Calculus"}
    ]
