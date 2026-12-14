import unittest

from modules.matching import find_matches


class MatchingBehaviorTests(unittest.TestCase):
    def test_matches_are_case_insensitive_scored_and_sorted(self):
        current_user = {
            "name": "Current User",
            "email": "current@example.test",
            "know": ["Python", "HTML", "Python"],
            "want": ["Java", "SQL", "SQL"],
        }
        users = [
            {
                "name": "One-way Match",
                "email": "one-way@example.test",
                "know": ["java"],
                "want": [],
            },
            {
                "name": "No Match",
                "email": "none@example.test",
                "know": ["C++"],
                "want": ["Design"],
            },
            {
                "name": "Mutual Match",
                "email": "mutual@example.test",
                "know": ["JAVA", "sql", "Java"],
                "want": ["python", "HTML"],
            },
            current_user,
        ]

        matches = find_matches(current_user, users)

        self.assertEqual(
            [user["name"] for user in matches],
            ["Mutual Match", "One-way Match"],
        )
        self.assertEqual(
            [user["compatibility_score"] for user in matches],
            [100, 25],
        )
        self.assertEqual(matches[0]["skills_to_learn"], ["java", "sql"])
        self.assertEqual(matches[0]["skills_to_teach"], ["html", "python"])
        self.assertEqual(matches[1]["skills_to_teach"], [])


if __name__ == "__main__":
    unittest.main()
