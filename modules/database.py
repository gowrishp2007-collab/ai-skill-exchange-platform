
import sqlite3
import json
import os
from urllib.parse import parse_qs, unquote, urlsplit


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "skill_exchange.db")
_DATABASE_URL = os.environ.get("DATABASE_URL")


def configure_database(database_url=None):
    global _DATABASE_URL
    _DATABASE_URL = database_url or None


def get_connection():
    if _DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row

        parsed_url = urlsplit(_DATABASE_URL)
        database_name = parsed_url.path.lstrip("/")
        username = unquote(parsed_url.username or "")
        password = unquote(parsed_url.password or "")

        if (
            parsed_url.scheme not in ("postgres", "postgresql")
            or not parsed_url.hostname
            or not username
            or not password
            or not database_name
        ):
            raise ValueError(
                "DATABASE_URL must be a complete PostgreSQL connection URI."
            )

        query_options = parse_qs(parsed_url.query)
        return psycopg.connect(
            host=parsed_url.hostname,
            port=parsed_url.port or 5432,
            dbname=database_name,
            user=username,
            password=password,
            sslmode=query_options.get("sslmode", ["require"])[0],
            application_name="skill_exchange",
            options="",
            row_factory=dict_row,
        )

    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def _execute(cursor, query, parameters=()):
    if _DATABASE_URL:
        query = query.replace("?", "%s")
    cursor.execute(query, parameters)


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

def initialize_db():

    conn = get_connection()
    cursor = conn.cursor()

    id_type = (
        "BIGSERIAL PRIMARY KEY"
        if _DATABASE_URL else "INTEGER PRIMARY KEY AUTOINCREMENT"
    )
    skill_id_type = "BIGINT" if _DATABASE_URL else "INTEGER"

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id {id_type},
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            know TEXT DEFAULT '[]',
            want TEXT DEFAULT '[]',
            education TEXT DEFAULT '',
            experience TEXT DEFAULT '',
            offered_skills TEXT DEFAULT '[]',
            learning_skills TEXT DEFAULT '[]'
        )
    """.format(id_type=id_type))

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id {id_type},
            user_email TEXT NOT NULL,
            name TEXT NOT NULL,
            category TEXT DEFAULT 'Other',
            experience TEXT DEFAULT 'Beginner',
            description TEXT DEFAULT ''
        )
    """.format(id_type=id_type))

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interested_skills (
            id {id_type},
            user_email TEXT NOT NULL,
            skill_id {skill_id_type} NOT NULL,
            UNIQUE(user_email, skill_id)
        )
    """.format(id_type=id_type, skill_id_type=skill_id_type))

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roadmap_progress (
            id {id_type},
            user_email TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            completed_levels TEXT DEFAULT '[]',
            UNIQUE(user_email, skill_name)
        )
    """.format(id_type=id_type))

    if _DATABASE_URL:
        for table in (
            "users",
            "skills",
            "interested_skills",
            "roadmap_progress",
        ):
            cursor.execute(
                f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY"
            )

    conn.commit()
    conn.close()


# --------------------------------------------------
# USER FUNCTIONS
# --------------------------------------------------

def save_user(user):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        INSERT INTO users (
            name, email, know, want,
            education, experience,
            offered_skills, learning_skills
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(email) DO UPDATE SET
            name = excluded.name,
            know = excluded.know,
            want = excluded.want,
            education = excluded.education,
            experience = excluded.experience,
            offered_skills = excluded.offered_skills,
            learning_skills = excluded.learning_skills
    """, (
        user["name"],
        user["email"].strip().lower(),
        json.dumps(user.get("know", [])),
        json.dumps(user.get("want", [])),
        user.get("education", ""),
        user.get("experience", ""),
        json.dumps(user.get("offered_skills", [])),
        json.dumps(user.get("learning_skills", []))
    ))

    conn.commit()
    conn.close()
    return True


def get_users():

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, "SELECT * FROM users ORDER BY id DESC")

    rows = cursor.fetchall()
    conn.close()

    users = []

    for row in rows:
        user = dict(row)

        for field in [
            "know",
            "want",
            "offered_skills",
            "learning_skills"
        ]:
            try:
                user[field] = json.loads(user[field] or "[]")
            except (json.JSONDecodeError, TypeError):
                user[field] = []

        users.append(user)

    return users


# --------------------------------------------------
# SKILL FUNCTIONS
# --------------------------------------------------

def save_skill(skill, user_email):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        INSERT INTO skills (
            user_email,
            name,
            category,
            experience,
            description
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_email.strip().lower(),
        skill["name"],
        skill.get("category", "Other"),
        skill.get("experience", "Beginner"),
        skill.get("description", "")
    ))

    conn.commit()
    conn.close()


def get_skills():

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, "SELECT * FROM skills ORDER BY id DESC")

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


# --------------------------------------------------
# INTEREST FUNCTIONS
# --------------------------------------------------

def save_interest(user_email, skill_id):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        INSERT INTO interested_skills (
            user_email,
            skill_id
        )
        VALUES (?, ?)
        ON CONFLICT(user_email, skill_id) DO NOTHING
    """, (
        user_email.strip().lower(),
        skill_id
    ))

    conn.commit()
    conn.close()


def get_interested_skill_ids(user_email):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        SELECT skill_id
        FROM interested_skills
        WHERE user_email = ?
    """, (user_email.strip().lower(),))

    rows = cursor.fetchall()
    conn.close()

    return [row["skill_id"] for row in rows]


# --------------------------------------------------
# ROADMAP FUNCTIONS
# --------------------------------------------------

def save_roadmap_progress(user_email, skill_name, completed_levels):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        INSERT INTO roadmap_progress (
            user_email,
            skill_name,
            completed_levels
        )
        VALUES (?, ?, ?)

        ON CONFLICT(user_email, skill_name)
        DO UPDATE SET
            completed_levels = excluded.completed_levels
    """, (
        user_email.strip().lower(),
        skill_name,
        json.dumps(completed_levels)
    ))

    conn.commit()
    conn.close()


def get_roadmap_progress(user_email):

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        SELECT skill_name, completed_levels
        FROM roadmap_progress
        WHERE user_email = ?
    """, (user_email.strip().lower(),))

    rows = cursor.fetchall()
    conn.close()

    progress = {}

    for row in rows:
        try:
            progress[row["skill_name"]] = json.loads(
                row["completed_levels"] or "[]"
            )
        except (json.JSONDecodeError, TypeError):
            progress[row["skill_name"]] = []

    return progress


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

def get_user_analytics(user_email):

    email = user_email.strip().lower()

    conn = get_connection()
    cursor = conn.cursor()

    _execute(cursor, """
        SELECT COUNT(*) AS total
        FROM skills
        WHERE user_email = ?
    """, (email,))

    total_skills = cursor.fetchone()["total"]

    _execute(cursor, """
        SELECT COUNT(*) AS total
        FROM interested_skills
        WHERE user_email = ?
    """, (email,))

    total_interests = cursor.fetchone()["total"]

    _execute(cursor, """
        SELECT completed_levels
        FROM roadmap_progress
        WHERE user_email = ?
    """, (email,))

    rows = cursor.fetchall()

    completed_levels = 0

    for row in rows:
        try:
            levels = json.loads(row["completed_levels"] or "[]")
            completed_levels += len(levels)
        except (json.JSONDecodeError, TypeError):
            pass

    conn.close()

    return {
        "total_skills": total_skills,
        "total_interests": total_interests,
        "completed_levels": completed_levels
    }
