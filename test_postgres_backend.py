import unittest
from unittest.mock import patch

from modules import database


class RecordingCursor:
    def __init__(self):
        self.queries = []

    def execute(self, query, parameters=()):
        self.queries.append((query, parameters))


class RecordingConnection:
    def __init__(self):
        self.recording_cursor = RecordingCursor()

    def cursor(self):
        return self.recording_cursor

    def commit(self):
        pass

    def close(self):
        pass


class PostgresBackendTests(unittest.TestCase):
    def test_initializer_uses_postgres_identity_columns(self):
        connection = RecordingConnection()
        with patch.object(database, "_DATABASE_URL", "postgresql://test"), patch(
            "psycopg.connect",
            return_value=connection,
        ):
            database.initialize_db()

        schema = " ".join(query for query, _ in connection.recording_cursor.queries)
        self.assertIn("BIGSERIAL PRIMARY KEY", schema)
        self.assertIn("skill_id BIGINT NOT NULL", schema)
        self.assertNotIn("AUTOINCREMENT", schema)
        self.assertIn(
            "ALTER TABLE users ENABLE ROW LEVEL SECURITY",
            schema,
        )

    def test_postgres_queries_use_psycopg_placeholders(self):
        cursor = RecordingCursor()
        with patch.object(database, "_DATABASE_URL", "postgresql://test"):
            database._execute(
                cursor,
                "SELECT * FROM users WHERE email = ? AND id = ?",
                ("learner@example.test", 7),
            )

        self.assertEqual(
            cursor.queries,
            [
                (
                    "SELECT * FROM users WHERE email = %s AND id = %s",
                    ("learner@example.test", 7),
                )
            ],
        )


if __name__ == "__main__":
    unittest.main()
