
import sqlite3

from database import db_manager


def test_database_initialization(
    tmp_path,
    monkeypatch
):

    test_db = tmp_path / "test_atlasmind.db"

    monkeypatch.setattr(
        db_manager,
        "DB_PATH",
        test_db
    )

    db_manager.initialize_database()

    assert test_db.exists()

    with sqlite3.connect(test_db) as connection:

        tables = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table'"
        ).fetchall()

    names = {table[0] for table in tables}

    assert "journeys" in names
    assert "journey_versions" in names
