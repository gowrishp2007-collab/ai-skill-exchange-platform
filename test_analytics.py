import os
import tempfile
import unittest

from modules import database
from streamlit.testing.v1 import AppTest


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.temp_dir.name, "analytics.db")
        database.initialize_db()

        self.email = "analytics@example.test"
        database.save_user({
            "name": "Analytics Test",
            "email": self.email,
            "know": ["Python"],
            "want": ["SQL"],
        })

        database.save_skill(
            {
                "name": "Python",
                "category": "Programming",
                "experience": "Advanced",
                "description": "Python lessons",
            },
            self.email,
        )
        database.save_skill(
            {
                "name": "SQL",
                "category": "Database",
                "experience": "Intermediate",
                "description": "SQL lessons",
            },
            self.email,
        )
        skills = database.get_skills()
        python_skill = next(skill for skill in skills if skill["name"] == "Python")
        database.save_interest(self.email, python_skill["id"])
        database.save_roadmap_progress(self.email, "Python", [0, 2])
        database.save_roadmap_progress(self.email, "SQL", [1])

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_analytics_page_displays_database_totals(self):
        app = AppTest.from_file(
            os.path.abspath("dharshan_app.py"),
            default_timeout=20,
        ).run()
        self.assertFalse(app.exception)

        app.sidebar.radio[0].set_value("Analytics")
        app.run()
        self.assertFalse(app.exception)

        metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(metrics["Skills Offered"], "2")
        self.assertEqual(metrics["Interested Skills"], "1")
        self.assertEqual(metrics["Completed Roadmap Levels"], "3")


if __name__ == "__main__":
    unittest.main()
