
import sqlite3

from pathlib import Path
from contextlib import contextmanager


DB_PATH = Path(__file__).resolve().parent / "atlasmind.db"


@contextmanager
def get_connection():

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():

    with get_connection() as connection:

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS journeys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destination TEXT NOT NULL,
                duration INTEGER NOT NULL,
                budget INTEGER NOT NULL,
                travelers INTEGER NOT NULL,
                estimated_cost INTEGER NOT NULL,
                itinerary_json TEXT NOT NULL,
                favorite INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS journey_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                journey_id INTEGER NOT NULL,
                itinerary_json TEXT NOT NULL,
                budget INTEGER NOT NULL,
                travelers INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (journey_id)
                REFERENCES journeys(id)
                ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_journey_destination
            ON journeys(destination);
        """)


def save_journey(itinerary, budget, travelers):

    initialize_database()

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO journeys (
                destination,
                duration,
                budget,
                travelers,
                estimated_cost,
                itinerary_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                itinerary.destination,
                itinerary.duration,
                budget,
                travelers,
                itinerary.total_estimated_cost,
                itinerary.model_dump_json()
            )
        )

        return cursor.lastrowid


def get_all_journeys():

    initialize_database()

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM journeys
            ORDER BY updated_at DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_journey(journey_id):

    initialize_database()

    with get_connection() as connection:

        row = connection.execute(
            "SELECT * FROM journeys WHERE id = ?",
            (journey_id,)
        ).fetchone()

        return dict(row) if row else None


def toggle_favorite(journey_id):

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE journeys
            SET favorite = 1 - favorite
            WHERE id = ?
            """,
            (journey_id,)
        )


def delete_journey(journey_id):

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM journeys WHERE id = ?",
            (journey_id,)
        )


def update_journey(
    journey_id,
    itinerary,
    budget,
    travelers
):

    with get_connection() as connection:

        connection.execute("BEGIN IMMEDIATE")

        original = connection.execute(
            "SELECT * FROM journeys WHERE id = ?",
            (journey_id,)
        ).fetchone()

        if original is None:
            raise ValueError("Journey not found.")

        connection.execute(
            """
            INSERT INTO journey_versions (
                journey_id,
                itinerary_json,
                budget,
                travelers
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                journey_id,
                original["itinerary_json"],
                original["budget"],
                original["travelers"]
            )
        )

        connection.execute(
            """
            UPDATE journeys
            SET destination = ?,
                duration = ?,
                budget = ?,
                travelers = ?,
                estimated_cost = ?,
                itinerary_json = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                itinerary.destination,
                itinerary.duration,
                budget,
                travelers,
                itinerary.total_estimated_cost,
                itinerary.model_dump_json(),
                journey_id
            )
        )


def get_journey_versions(journey_id):

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM journey_versions
            WHERE journey_id = ?
            ORDER BY id DESC
            """,
            (journey_id,)
        ).fetchall()

        return [dict(row) for row in rows]
