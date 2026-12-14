
from modules.matching import find_matches

current_user = {
    "name": "Gowrish",
    "email": "gowrish@gmail.com",
    "know": ["python", "html"],
    "want": ["java", "sql"]
}

test_users = [
    {
        "name": "Partial Match",
        "email": "partial@gmail.com",
        "know": ["java"],
        "want": ["python"]
    },
    {
        "name": "No Match",
        "email": "nomatch@gmail.com",
        "know": ["c", "c++"],
        "want": ["design"]
    },
    {
        "name": "Duplicate Skills",
        "email": "duplicate@gmail.com",
        "know": ["java", "java"],
        "want": ["python", "python"]
    },
    {
        "name": "Empty Skills",
        "email": "empty@gmail.com",
        "know": [],
        "want": []
    }
]

results = find_matches(current_user, test_users)

print("EDGE CASE TEST RESULTS")
print("----------------------")

for user in results:
    print("Name:", user["name"])
    print("Score:", user["compatibility_score"])
    print("Learn:", user["skills_to_learn"])
    print("Teach:", user["skills_to_teach"])
    print("----------------------")
