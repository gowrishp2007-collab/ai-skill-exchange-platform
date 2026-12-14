import os
import tempfile
import unittest

from modules import database


class SaveUserTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.temp_dir.name, "test.db")
        database.initialize_db()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_save_user_returns_success_and_updates_existing_email(self):
        user = {
            "name": "First Name",
            "email": "test@example.com",
            "know": ["Python"],
            "want": ["SQL"],
        }

        self.assertTrue(database.save_user(user))

        user["name"] = "Updated Name"
        self.assertTrue(database.save_user(user))

        saved_users = database.get_users()
        self.assertEqual(len(saved_users), 1)
        self.assertEqual(saved_users[0]["name"], "Updated Name")

    def test_roadmap_progress_is_available_after_a_fresh_read(self):
        database.save_roadmap_progress(
            "TEST@example.com",
            "Python",
            [0, 2],
        )

        self.assertEqual(
            database.get_roadmap_progress("test@example.com"),
            {"Python": [0, 2]},
        )


if __name__ == "__main__":
    unittest.main()
