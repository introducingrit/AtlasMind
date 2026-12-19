
from database.db_manager import (
    initialize_database,
    get_all_journeys,
    get_connection,
    DB_PATH
)


initialize_database()

assert DB_PATH.exists()

with get_connection() as connection:

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """).fetchall()

    table_names = [
        table["name"]
        for table in tables
    ]

    assert "journeys" in table_names

    assert "journey_versions" in table_names

    print("\n===== ATLASMIND DATABASE =====\n")

    print("Database location:", DB_PATH)

    print("Tables:", table_names)

    print("Saved journeys:", len(get_all_journeys()))

print("\nDatabase initialization successful!")
