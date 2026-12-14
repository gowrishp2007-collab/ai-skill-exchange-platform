
from modules.database import get_users
from modules.matching import find_matches

users = get_users()

current_user = users[0]

sample_user = {
    "id": 3,
    "name": "Dharshan",
    "email": "dharshan_test@example.com",
    "know": ["Java", "SQL"],
    "want": ["Python", "HTML"]
}

test_users = users + [sample_user]

matches = find_matches(current_user, test_users)

print("\nSKILL EXCHANGE MATCHING RESULTS")
print("--------------------------------")

for user in matches:
    print("Name:", user["name"])
    print("Compatibility:", user["compatibility_score"], "%")
    print("Skills to Learn:", user["skills_to_learn"])
    print("Skills to Teach:", user["skills_to_teach"])
    print("--------------------------------")
