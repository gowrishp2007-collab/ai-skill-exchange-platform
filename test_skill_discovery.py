import os
import tempfile
import unittest

from modules import database
from streamlit.testing.v1 import AppTest


class SkillDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.temp_dir.name, "skills.db")
        database.initialize_db()

        database.save_user({
            "name": "Teacher",
            "email": "teacher@example.test",
            "know": ["Python"],
            "want": ["SQL"],
        })
        database.save_user({
            "name": "Learner",
            "email": "learner@example.test",
            "know": ["SQL"],
            "want": ["Python"],
        })

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_skill_offer_search_and_interest_flow(self):
        app = AppTest.from_file(
            os.path.abspath("dharshan_app.py"),
            default_timeout=20,
        ).run()
        self.assertFalse(app.exception)

        app.sidebar.selectbox[0].set_value("teacher@example.test")
        app.sidebar.radio[0].set_value("Offer a Skill")
        app.run()
        self.assertFalse(app.exception)

        next(widget for widget in app.text_input if widget.label == "Skill Name").set_value(
            "Python"
        )
        next(
            widget for widget in app.text_area
            if widget.label == "Skill Description"
        ).set_value("Beginner Python lessons")
        next(
            widget for widget in app.button
            if widget.label == "Add My Skill"
        ).click()
        app.run()
        self.assertFalse(app.exception)

        offered_skill = next(
            skill for skill in database.get_skills()
            if skill["user_email"] == "teacher@example.test"
        )

        app.sidebar.selectbox[0].set_value("learner@example.test")
        app.sidebar.radio[0].set_value("Find a Skill")
        app.run()
        self.assertFalse(app.exception)

        next(
            widget for widget in app.text_input
            if widget.label == "Search Skills"
        ).set_value("Python")
        app.run()
        next(
            widget for widget in app.button
            if widget.label == "Interested"
        ).click()
        app.run()
        self.assertFalse(app.exception)

        self.assertIn(
            offered_skill["id"],
            database.get_interested_skill_ids("learner@example.test"),
        )


if __name__ == "__main__":
    unittest.main()
