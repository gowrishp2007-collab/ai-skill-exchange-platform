import os
import tempfile
import unittest

from modules import database
from streamlit.testing.v1 import AppTest


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.temp_dir.name, "navigation.db")
        database.initialize_db()

        database.save_user({
            "name": "Navigator",
            "email": "navigator@example.test",
            "know": ["Python"],
            "want": ["SQL"],
        })
        database.save_user({
            "name": "Partner",
            "email": "partner@example.test",
            "know": ["SQL"],
            "want": ["Python"],
        })
        database.save_skill(
            {
                "name": "SQL",
                "category": "Database",
                "experience": "Intermediate",
                "description": "Database lessons",
            },
            "partner@example.test",
        )
        database.save_skill(
            {
                "name": "Python",
                "category": "Programming",
                "experience": "Advanced",
                "description": "Python lessons",
            },
            "navigator@example.test",
        )
        partner_skill = next(
            skill for skill in database.get_skills()
            if skill["user_email"] == "partner@example.test"
        )
        database.save_interest("navigator@example.test", partner_skill["id"])
        database.save_roadmap_progress("navigator@example.test", "Python", [0])

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_all_eight_pages_render_without_exceptions(self):
        app = AppTest.from_file(
            os.path.abspath("dharshan_app.py"),
            default_timeout=20,
        ).run()
        self.assertFalse(app.exception)

        app.sidebar.selectbox[0].set_value("navigator@example.test")
        app.run()

        pages = [
            "Home Dashboard",
            "My Profile",
            "Offer a Skill",
            "Find a Skill",
            "Skill Matching",
            "Learning Roadmap",
            "Analytics",
            "About Project",
        ]
        for page in pages:
            with self.subTest(page=page):
                app.sidebar.radio[0].set_value(page)
                app.run()
                self.assertFalse(app.exception, f"{page} raised an app exception")


if __name__ == "__main__":
    unittest.main()
