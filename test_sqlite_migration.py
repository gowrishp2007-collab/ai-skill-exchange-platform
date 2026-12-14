import sqlite3
import unittest
from contextlib import closing, nullcontext
from unittest.mock import patch

from modules import database
from migrate_sqlite_to_postgres import (
    build_database_url,
    create_local_backup,
    migrate_records,
)


class RecordingCursor:
    def __init__(self):
        self.queries = []
        self.result = None
        self.inserted = []

    def execute(self, query, parameters=()):
        self.queries.append((query, parameters))
        if query.startswith("SELECT COUNT(*)"):
            self.result = {"total": 0}
        else:
            self.result = None

    def executemany(self, query, parameters):
        self.inserted.append((query, list(parameters)))

    def fetchone(self):
        return self.result


class RecordingConnection:
    def __init__(self):
        self.recording_cursor = RecordingCursor()

    def cursor(self):
        return self.recording_cursor

    def transaction(self):
        return nullcontext()


class SqliteMigrationTests(unittest.TestCase):
    def test_connection_builder_encodes_password_and_drops_extra_options(self):
        connection_template = (
            "postgresql://postgres.project:[YOUR-PASSWORD]@"
            "aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres"
            "?sslmode=require&options=oversized"
        )

        database_url = build_database_url(
            connection_template,
            "p@ss:/[]",
        )

        self.assertEqual(
            database_url,
            "postgresql://postgres.project:p%40ss%3A%2F%5B%5D@"
            "aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres"
            "?sslmode=require",
        )

    def make_source_database(self):
        connection = sqlite3.connect(":memory:")
        connection.row_factory = sqlite3.Row
        connection.executescript("""
            CREATE TABLE users (
                id INTEGER, name TEXT, email TEXT, know TEXT, want TEXT,
                education TEXT, experience TEXT, offered_skills TEXT,
                learning_skills TEXT
            );
            CREATE TABLE skills (
                id INTEGER, user_email TEXT, name TEXT, category TEXT,
                experience TEXT, description TEXT
            );
            CREATE TABLE interested_skills (
                id INTEGER, user_email TEXT, skill_id INTEGER
            );
            CREATE TABLE roadmap_progress (
                id INTEGER, user_email TEXT, skill_name TEXT,
                completed_levels TEXT
            );
            INSERT INTO users VALUES (
                7, 'Learner', 'learner@example.test', '["Python"]', '[]',
                '', '', '["Python"]', '[]'
            );
            INSERT INTO skills VALUES (
                12, 'learner@example.test', 'Python', 'Programming',
                'Beginner', 'Python lessons'
            );
            INSERT INTO interested_skills VALUES (
                4, 'learner@example.test', 12
            );
            INSERT INTO roadmap_progress VALUES (
                9, 'learner@example.test', 'Python', '[0]'
            );
        """)
        return connection

    def test_migration_preserves_ids_and_reports_table_counts(self):
        source = self.make_source_database()
        target = RecordingConnection()
        try:
            counts = migrate_records(source, target)
        finally:
            source.close()

        self.assertEqual(
            counts,
            {
                "users": 1,
                "skills": 1,
                "interested_skills": 1,
                "roadmap_progress": 1,
            },
        )
        inserted = target.recording_cursor.inserted
        self.assertEqual(
            [values[0][0] for _, values in inserted],
            [7, 12, 4, 9],
        )
        self.assertEqual(inserted[2][1][0][2], 12)

    def test_migration_stops_if_any_target_table_contains_records(self):
        source = self.make_source_database()
        target = RecordingConnection()
        target.recording_cursor.result = {"total": 1}
        try:
            with patch.object(
                target.recording_cursor,
                "execute",
                side_effect=[
                    None,
                    {"total": 1},
                ],
            ):
                with self.assertRaisesRegex(RuntimeError, "not empty"):
                    migrate_records(source, target)
        finally:
            source.close()

        self.assertEqual(target.recording_cursor.inserted, [])

    def test_local_backup_contains_source_records(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = os.path.join(temp_dir, "source.db")
            data_dir = os.path.join(temp_dir, "data")
            os.makedirs(data_dir)
            source = sqlite3.connect(source_path)
            source.execute("CREATE TABLE sample (value TEXT)")
            source.execute("INSERT INTO sample VALUES ('preserved')")
            source.commit()
            source.close()

            with patch.object(database, "DB_PATH", source_path), patch.object(
                database,
                "DATA_DIR",
                data_dir,
            ):
                backup_path = create_local_backup()

            with closing(sqlite3.connect(backup_path)) as backup:
                value = backup.execute(
                    "SELECT value FROM sample"
                ).fetchone()[0]

        self.assertEqual(value, "preserved")


if __name__ == "__main__":
    unittest.main()
