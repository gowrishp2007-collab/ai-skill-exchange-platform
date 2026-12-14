import getpass
import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from modules import database


TABLE_COLUMNS = {
    "users": (
        "id", "name", "email", "know", "want", "education",
        "experience", "offered_skills", "learning_skills",
    ),
    "skills": (
        "id", "user_email", "name", "category", "experience",
        "description",
    ),
    "interested_skills": ("id", "user_email", "skill_id"),
    "roadmap_progress": (
        "id", "user_email", "skill_name", "completed_levels",
    ),
}


def create_local_backup():
    if not os.path.isfile(database.DB_PATH):
        raise FileNotFoundError(
            f"Local SQLite database was not found: {database.DB_PATH}"
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = os.path.join(
        database.DATA_DIR,
        f"skill_exchange_backup_{timestamp}.db",
    )
    source_uri = Path(database.DB_PATH).as_uri() + "?mode=ro"

    with closing(sqlite3.connect(source_uri, uri=True)) as source:
        with closing(sqlite3.connect(backup_path)) as backup:
            source.backup(backup)

    return backup_path


def migrate_records(source_connection, target_connection):
    source_cursor = source_connection.cursor()
    target_cursor = target_connection.cursor()

    for table in TABLE_COLUMNS:
        target_cursor.execute(
            f"SELECT COUNT(*) AS total FROM {table}"
        )
        if target_cursor.fetchone()["total"]:
            raise RuntimeError(
                f"Target table '{table}' is not empty; migration stopped."
            )

    counts = {}
    with target_connection.transaction():
        for table, columns in TABLE_COLUMNS.items():
            column_list = ", ".join(columns)
            placeholders = ", ".join("%s" for _ in columns)
            source_cursor.execute(f"SELECT * FROM {table} ORDER BY id")
            rows = source_cursor.fetchall()
            counts[table] = len(rows)

            if rows:
                insert_sql = (
                    f"INSERT INTO {table} ({column_list}) "
                    f"VALUES ({placeholders})"
                )
                target_cursor.executemany(
                    insert_sql,
                    [
                        tuple(row[column] for column in columns)
                        for row in rows
                    ],
                )

            target_cursor.execute(
                f"""
                SELECT setval(
                    pg_get_serial_sequence('{table}', 'id'),
                    COALESCE(MAX(id), 1),
                    MAX(id) IS NOT NULL
                )
                FROM {table}
                """
            )

    return counts


def main():
    database_url = getpass.getpass(
        "Supabase session-pooler DATABASE_URL (input hidden): "
    ).strip()
    if not database_url:
        raise ValueError("A Supabase DATABASE_URL is required.")

    backup_path = create_local_backup()
    database.configure_database(database_url)
    database.initialize_db()

    source_uri = Path(database.DB_PATH).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(source_uri, uri=True)) as source_connection:
        source_connection.row_factory = sqlite3.Row
        with database.get_connection() as target_connection:
            counts = migrate_records(source_connection, target_connection)

    print(f"Local database backup created: {backup_path}")
    print("Migrated record counts:")
    for table, count in counts.items():
        print(f"- {table}: {count}")


if __name__ == "__main__":
    main()
