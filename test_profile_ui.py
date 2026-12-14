import os
import tempfile
import unittest

from modules import database
from streamlit.testing.v1 import AppTest


class ProfileUiTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.temp_dir.name, "profiles.db")
        database.initialize_db()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def open_profile_page(self):
        app = AppTest.from_file(
            os.path.abspath("dharshan_app.py"),
            default_timeout=20,
        ).run()
        app.sidebar.radio[0].set_value("My Profile")
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_new_profile_is_saved_from_the_ui(self):
        app = self.open_profile_page()

        next(widget for widget in app.text_input if widget.label == "Full Name").set_value(
            "New Learner"
        )
        next(
            widget for widget in app.text_input
            if widget.label == "Email Address"
        ).set_value("new@example.test")
        next(
            widget for widget in app.button
            if widget.label == "Save My Profile"
        ).click()
        app.run()

        self.assertFalse(app.exception)
        users = database.get_users()
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0]["email"], "new@example.test")
        self.assertEqual(users[0]["name"], "New Learner")

    def test_existing_email_updates_the_same_profile(self):
        database.save_user({
            "name": "Original Name",
            "email": "existing@example.test",
            "know": ["Python"],
            "want": ["SQL"],
        })
        app = self.open_profile_page()

        next(widget for widget in app.text_input if widget.label == "Full Name").set_value(
            "Updated Name"
        )
        next(
            widget for widget in app.button
            if widget.label == "Save My Profile"
        ).click()
        app.run()

        self.assertFalse(app.exception)
        users = database.get_users()
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0]["name"], "Updated Name")


if __name__ == "__main__":
    unittest.main()
