
from modules.database import initialize_db, save_user, get_users

# Create database and users table
initialize_db()

# Sample user
user = {
    "name": "Gowrish",
    "email": "gowrish_test@example.com",
    "know": ["Python", "HTML"],
    "want": ["Java", "SQL"]
}

# Save user
result = save_user(user)

if result:
    print("User saved successfully!")
else:
    print("User already exists!")

# Retrieve users
users = get_users()

print("\nRegistered Users:")

for item in users:
    print(item)
