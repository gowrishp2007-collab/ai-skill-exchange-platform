import unittest
from unittest.mock import ANY, patch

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
        with patch.object(
            database,
            "_DATABASE_URL",
            "postgresql://postgres:secret@localhost:5432/test",
        ), patch(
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

    def test_connection_filters_pooler_options_and_decodes_password(self):
        database_url = (
            "postgresql://postgres.project:p%40ss%3Aword@"
            "aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres"
            "?sslmode=require&options=oversized&application_name=too-long"
        )
        with patch.object(database, "_DATABASE_URL", database_url), patch(
            "psycopg.connect",
            return_value=object(),
        ) as connect:
            database.get_connection()

        self.assertEqual(
            connect.call_args.kwargs,
            {
                "host": "aws-1-ap-southeast-1.pooler.supabase.com",
                "port": 5432,
                "dbname": "postgres",
                "user": "postgres.project",
                "password": "p@ss:word",
                "sslmode": "require",
                "application_name": "skill_exchange",
                "options": "",
                "row_factory": ANY,
            },
        )


if __name__ == "__main__":
    unittest.main()
