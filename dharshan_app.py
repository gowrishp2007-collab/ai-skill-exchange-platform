
import os

import streamlit as st
import pandas as pd
import altair as alt
from streamlit.errors import StreamlitSecretNotFoundError
from supabase_auth.errors import AuthApiError

from modules.auth import (
    clear_auth_session,
    get_authenticated_email,
    get_supabase_auth_client,
    render_auth_page,
)
from modules.database import (
    configure_database,
    initialize_db,
    save_user,
    get_users,
    save_skill,
    get_skills,
    save_interest,
    get_interested_skill_ids,
    save_roadmap_progress,
    get_roadmap_progress,
    get_user_analytics
)

from modules.matching import find_matches


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Skill Exchange AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


def _read_secret(name):
    try:
        return st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None


@st.cache_resource
def _initialize_postgres_database(database_url):
    configure_database(database_url)
    initialize_db()


SUPABASE_URL = _read_secret("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = _read_secret("SUPABASE_PUBLISHABLE_KEY")
DATABASE_URL = (
    _read_secret("DATABASE_URL")
    or os.environ.get("DATABASE_URL")
)

AUTH_ENABLED = bool(
    SUPABASE_URL or SUPABASE_PUBLISHABLE_KEY or DATABASE_URL
)

if AUTH_ENABLED:
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY or not DATABASE_URL:
        st.error(
            "Deployment configuration is incomplete. "
            "Set SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, and DATABASE_URL."
        )
        st.stop()

    _initialize_postgres_database(DATABASE_URL)
else:
    configure_database()
    initialize_db()


# ==================================================
# FUTURISTIC CSS - ORIGINAL UI STYLE
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, #102b4c 0%, transparent 40%),
        #070D19;
    color: #EAF4FF;
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1425, #080E19);
    border-right: 1px solid #173B5B;
}

[data-testid="stSidebar"] h1 {
    color: #5DDCFF;
    font-size: 24px;
}

[data-testid="stSidebar"] p {
    color: #9BB7D1;
}

.stApp h1, .stApp h2, .stApp h3 {
    color: #F0F8FF;
}

.hero {
    background: linear-gradient(120deg, #102B4A, #10203A, #101A30);
    border: 1px solid #17608A;
    border-radius: 20px;
    padding: 35px;
    margin-bottom: 25px;
    box-shadow: 0 0 30px rgba(0, 180, 255, 0.10);
}

.hero-tag {
    color: #51D9FF;
    font-size: 12px;
    letter-spacing: 3px;
    font-weight: 700;
}

.hero-title {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 800;
    margin-top: 12px;
}

.hero-text {
    color: #A9C4DF;
    font-size: 15px;
    margin-top: 10px;
}

.section-heading {
    font-size: 21px;
    font-weight: 700;
    color: #EAF6FF;
    margin: 22px 0 15px 0;
}

.stat-card {
    background: linear-gradient(145deg, #132740, #0D192B);
    border: 1px solid #20517A;
    border-radius: 16px;
    padding: 22px;
    min-height: 145px;
    box-shadow: inset 0 0 20px rgba(0, 170, 255, 0.035);
    transition: 0.3s;
}

.stat-card:hover {
    border-color: #39CFFF;
    box-shadow: 0 0 20px rgba(0, 190, 255, 0.16);
}

.stat-icon {
    font-size: 24px;
}

.stat-label {
    color: #91B1CC;
    font-size: 13px;
    margin-top: 12px;
}

.stat-number {
    color: #54D8FF;
    font-size: 30px;
    font-weight: 800;
    margin-top: 5px;
}

.skill-card {
    background: linear-gradient(145deg, #13253C, #0C1728);
    border: 1px solid #25435F;
    border-radius: 15px;
    padding: 22px;
    min-height: 145px;
    transition: 0.3s;
}

.skill-card:hover {
    border-color: #39D8FF;
    transform: translateY(-3px);
}

.skill-icon {
    font-size: 28px;
}

.skill-title {
    font-size: 17px;
    font-weight: 700;
    color: #E7F6FF;
    margin-top: 12px;
}

.skill-desc {
    font-size: 12px;
    color: #92AFC8;
    margin-top: 7px;
}

.panel {
    background: #101E31;
    border: 1px solid #24415F;
    border-radius: 16px;
    padding: 22px;
    min-height: 180px;
}

.panel-title {
    color: #56D9FF;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 15px;
}

.panel-text {
    color: #B4C8DA;
    font-size: 13px;
    line-height: 2;
}

div.stButton > button {
    background: linear-gradient(90deg, #087FC2, #13BFE9);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    padding: 10px 20px;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #13BFE9, #087FC2);
    color: white;
    border: 1px solid #6CEAFF;
}

hr {
    border-color: #203A55;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# ROADMAP DATA
# ==================================================

ROADMAPS = {
    "Python": [
        "Python Fundamentals",
        "Variables and Data Types",
        "Conditions and Loops",
        "Functions and Modules",
        "Object-Oriented Programming",
        "Python Mini Project"
    ],

    "Python Programming": [
        "Python Fundamentals",
        "Variables and Data Types",
        "Conditions and Loops",
        "Functions and Modules",
        "Object-Oriented Programming",
        "Python Mini Project"
    ],

    "Machine Learning": [
        "Introduction to Machine Learning",
        "Python for Machine Learning",
        "Data Preprocessing",
        "Supervised Learning",
        "Unsupervised Learning",
        "Machine Learning Mini Project"
    ],

    "Web Development": [
        "HTML Fundamentals",
        "CSS Styling",
        "JavaScript Basics",
        "Frontend Development",
        "Backend Development",
        "Full Stack Mini Project"
    ],

    "Data Science": [
        "Introduction to Data Science",
        "Python and NumPy",
        "Data Analysis with Pandas",
        "Data Visualization",
        "Statistics Fundamentals",
        "Data Science Mini Project"
    ],

    "Java": [
        "Java Introduction",
        "Variables and Data Types",
        "Conditions and Loops",
        "Methods and Arrays",
        "Object-Oriented Programming",
        "Java Mini Project"
    ],

    "SQL": [
        "Database Introduction",
        "SQL Basics",
        "SELECT and WHERE",
        "Joins and Relationships",
        "Grouping and Functions",
        "Database Project"
    ],

    "Cybersecurity": [
        "Introduction to Cybersecurity",
        "Networking Fundamentals",
        "Operating System Basics",
        "Security Concepts",
        "Ethical Security Practices",
        "Cybersecurity Mini Project"
    ]
}


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def safe_skill_list(value):

    if isinstance(value, list):
        return [
            str(skill).strip()
            for skill in value
            if str(skill).strip()
        ]

    return []


def get_current_profile():

    email = st.session_state.get("current_email")

    if not email:
        return None

    for user in get_users():

        user_email = str(user.get("email", "")).lower()

        if user_email == email.lower():
            return user

    return None


def get_user_skills(email):

    return [
        skill for skill in get_skills()
        if str(skill.get("user_email", "")).lower() == email.lower()
    ]


def update_roadmap_checkbox(email, skill_name, index, checkbox_key):

    progress = get_roadmap_progress(email)

    completed = progress.get(skill_name, [])

    checked = st.session_state.get(checkbox_key, False)

    if checked and index not in completed:
        completed.append(index)

    elif not checked and index in completed:
        completed.remove(index)

    save_roadmap_progress(
        email,
        skill_name,
        completed
    )


def get_all_categories():

    categories = sorted({
        skill.get("category") or "Other"
        for skill in get_skills()
    })

    return ["All Categories"] + categories


def show_profile_required():

    st.warning("Please create or select your profile first.")

    st.info("Go to My Profile and save your details.")


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("⚡ SKILL EXCHANGE")

st.sidebar.caption("INTELLIGENT LEARNING ECOSYSTEM")

st.sidebar.divider()

if AUTH_ENABLED:
    auth_client = get_supabase_auth_client(
        SUPABASE_URL,
        SUPABASE_PUBLISHABLE_KEY,
    )
    authenticated_email = get_authenticated_email()

    if not authenticated_email:
        st.sidebar.info("Sign in to access your profile.")
        render_auth_page(auth_client)
        st.stop()

    st.session_state["current_email"] = authenticated_email
    st.sidebar.caption(f"SIGNED IN: {authenticated_email}")

    if st.sidebar.button("Sign Out"):
        try:
            auth_client.auth.sign_out()
        except AuthApiError as error:
            st.sidebar.error(f"Sign out failed: {error.message}")
        else:
            clear_auth_session()
            st.rerun()

    users = get_users()

else:
    users = get_users()

    if users:
        email_options = [
            str(user["email"]).lower()
            for user in users
        ]

        current_email = st.session_state.get("current_email")

        if current_email not in email_options:
            st.session_state["current_email"] = email_options[0]

        selected_email = st.sidebar.selectbox(
            "CURRENT USER PROFILE",
            email_options,
            index=email_options.index(
                st.session_state["current_email"]
            ),
            key="active_profile_selector"
        )

        st.session_state["current_email"] = selected_email

    else:
        st.sidebar.info("No registered profiles yet.")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home Dashboard",
        "My Profile",
        "Offer a Skill",
        "Find a Skill",
        "Skill Matching",
        "Learning Roadmap",
        "Analytics",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### SYSTEM STATUS")

st.sidebar.success("● Interface Online")

st.sidebar.caption("AI SKILL EXCHANGE | V1.0")


profile = get_current_profile()


# ==================================================
# HOME DASHBOARD
# ==================================================

if page == "Home Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ INTELLIGENT SKILL NETWORK</div>
        <div class="hero-title">
            Learn. Exchange. Evolve.
        </div>
        <div class="hero-text">
            Welcome to the next generation of peer-to-peer
            skill sharing powered by intelligent matching.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">◈ Platform Intelligence Overview</div>',
        unsafe_allow_html=True
    )

    all_skills = get_skills()

    total_users = len(users)
    total_skills = len(all_skills)

    total_categories = len({
        skill.get("category") or "Other"
        for skill in all_skills
    })

    if profile:

        analytics = get_user_analytics(profile["email"])
        total_interests = analytics["total_interests"]

    else:

        total_interests = 0

    stats = [
        ("👥", "TOTAL USERS", total_users),
        ("◈", "AVAILABLE SKILLS", total_skills),
        ("🔗", "MY INTERESTS", total_interests),
        ("✦", "SKILL CATEGORIES", total_categories)
    ]

    c1, c2, c3, c4 = st.columns(4)

    for col, stat in zip([c1, c2, c3, c4], stats):

        with col:

            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">{stat[0]}</div>
                <div class="stat-label">{stat[1]}</div>
                <div class="stat-number">{stat[2]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">◈ Explore Knowledge Domains</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    skills = [
        ("🐍", "Python Programming", "Programming and automation"),
        ("🤖", "Artificial Intelligence", "AI and Machine Learning"),
        ("🌐", "Web Development", "Modern website development")
    ]

    for col, skill in zip([c1, c2, c3], skills):

        with col:

            st.markdown(f"""
            <div class="skill-card">
                <div class="skill-icon">{skill[0]}</div>
                <div class="skill-title">{skill[1]}</div>
                <div class="skill-desc">{skill[2]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">◈ Learning Network</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">✦ Intelligent Matching</div>
            <div class="panel-text">
                Discover learners with complementary skills.<br>
                Connect with people who can teach what you
                want to learn.<br>
                Build mutually beneficial learning connections.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">◈ Personalized Roadmaps</div>
            <div class="panel-text">
                Explore structured learning paths.<br>
                Follow progressive learning stages.<br>
                Track your skill development journey.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    st.caption(
        "SKILL EXCHANGE ECOSYSTEM | Learn Together. Grow Together."
    )


# ==================================================
# MY PROFILE
# ==================================================

elif page == "My Profile":

    st.title("◈ My Profile")

    st.write("Create and manage your learning profile.")

    st.markdown("---")

    skill_options = [
        "Python",
        "Java",
        "C++",
        "Machine Learning",
        "Web Development",
        "Data Science",
        "UI/UX Design",
        "Cybersecurity",
        "Cloud Computing",
        "SQL"
    ]

    if profile:

        current_know = safe_skill_list(
            profile.get("know", [])
        )

        current_want = safe_skill_list(
            profile.get("want", [])
        )

        current_email = profile.get("email", "").lower()

    else:

        current_know = []
        current_want = []
        current_email = "new_profile"

    # Profile-specific widget keys
    offered_key = f"offered_skills_{current_email}"
    learning_key = f"learning_skills_{current_email}"

    # Load saved skills from database
    if offered_key not in st.session_state:

        st.session_state[offered_key] = [
            skill for skill in current_know
            if skill in skill_options
        ]

    if learning_key not in st.session_state:

        st.session_state[learning_key] = [
            skill for skill in current_want
            if skill in skill_options
        ]

    with st.form("profile_form"):

        st.subheader("Personal Information")

        name = st.text_input(
            "Full Name",
            value=profile.get("name", "") if profile else ""
        )

        email = st.text_input(
            "Email Address",
            value=(
                profile.get("email", "")
                if profile else (
                    get_authenticated_email() if AUTH_ENABLED else ""
                )
            ),
            disabled=AUTH_ENABLED,
        )

        education_options = [
            "BSc", "BCA", "BE", "BTech", "MCA", "Other"
        ]

        current_education = (
            profile.get("education", "BSc")
            if profile else "BSc"
        )

        education_index = (
            education_options.index(current_education)
            if current_education in education_options else 0
        )

        education = st.selectbox(
            "Current Education",
            education_options,
            index=education_index
        )

        experience_options = [
            "Beginner", "Intermediate", "Advanced"
        ]

        current_experience = (
            profile.get("experience", "Beginner")
            if profile else "Beginner"
        )

        experience_index = (
            experience_options.index(current_experience)
            if current_experience in experience_options else 0
        )

        experience = st.selectbox(
            "Experience Level",
            experience_options,
            index=experience_index
        )

        st.markdown("---")

        st.subheader("Skills Information")

        offered_skills = st.multiselect(
            "Skills I Can Teach",
            options=skill_options,
            key=offered_key
        )

        learning_skills = st.multiselect(
            "Skills I Want to Learn",
            options=skill_options,
            key=learning_key
        )

        submitted = st.form_submit_button(
            "Save My Profile",
            use_container_width=True
        )

        if submitted:

            normalized_email = email.strip().lower()

            if AUTH_ENABLED and normalized_email != get_authenticated_email():

                st.error("The profile email must match your signed-in account.")

            elif not name.strip() or not normalized_email:

                st.warning("Please enter your name and email.")

            elif "@" not in normalized_email or "." not in normalized_email:

                st.warning("Please enter a valid email address.")

            else:

                user_data = {
                    "name": name.strip(),
                    "email": normalized_email,
                    "education": education,
                    "experience": experience,
                    "know": offered_skills,
                    "want": learning_skills,
                    "offered_skills": offered_skills,
                    "learning_skills": learning_skills
                }

                try:

                    save_user(user_data)

                    st.session_state["current_email"] = normalized_email

                    profile = user_data

                    st.success("Profile saved successfully to database!")

                except Exception as error:

                    st.error(f"Unable to save profile: {error}")

                    

    if profile:

        st.markdown("---")

        st.subheader("Your Saved Profile")

        st.write("**Name:**", profile["name"])
        st.write("**Email:**", profile["email"])
        st.write(
            "**Education:**",
            profile.get("education", "")
        )
        st.write(
            "**Experience:**",
            profile.get("experience", "")
        )

        st.write(
            "**Skills Offered:**",
            current_know
        )

        st.write(
            "**Skills to Learn:**",
            current_want
        )


# ==================================================
# OFFER A SKILL
# ==================================================

elif page == "Offer a Skill":

    st.title("◈ Offer a Skill")

    st.write("Share your knowledge and help others learn.")

    st.markdown("---")

    if not profile:

        show_profile_required()

    else:

        st.subheader("Add Your Skill")

        with st.form("offer_skill_form"):

            skill_name = st.text_input(
                "Skill Name",
                placeholder="Example: Python Programming"
            )

            category = st.selectbox(
                "Skill Category",
                [
                    "Programming",
                    "Artificial Intelligence",
                    "Web Development",
                    "Data Science",
                    "Cybersecurity",
                    "Design",
                    "Database",
                    "Other"
                ]
            )

            experience = st.selectbox(
                "Your Experience Level",
                ["Beginner", "Intermediate", "Advanced"]
            )

            description = st.text_area(
                "Skill Description",
                placeholder="Describe what you can teach..."
            )

            submitted = st.form_submit_button(
                "Add My Skill",
                use_container_width=True
            )

            if submitted:

                if skill_name.strip() and description.strip():

                    try:

                        save_skill(
                            {
                                "name": skill_name.strip(),
                                "category": category,
                                "experience": experience,
                                "description": description.strip()
                            },
                            profile["email"]
                        )

                        st.success(
                            "Your skill has been saved successfully!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to save skill: {error}"
                        )

                else:

                    st.warning(
                        "Please enter both skill name and description."
                    )

        st.markdown("---")

        st.subheader("My Offered Skills")

        my_skills = get_user_skills(profile["email"])

        if my_skills:

            for skill in my_skills:

                with st.container(border=True):

                    st.markdown(f"### ✦ {skill['name']}")

                    st.write(
                        "**Category:**",
                        skill.get("category", "Other")
                    )

                    st.write(
                        "**Experience:**",
                        skill.get("experience", "")
                    )

                    st.write(
                        "**Description:**",
                        skill.get("description", "")
                    )

        else:

            st.info("You haven't added any skills yet.")


# ==================================================
# FIND A SKILL
# ==================================================

elif page == "Find a Skill":

    st.title("◈ Find a Skill")

    st.write("Discover skills shared by other learners.")

    st.markdown("---")

    if not profile:

        show_profile_required()

    else:

        col1, col2 = st.columns([2, 1])

        with col1:

            search_query = st.text_input(
                "Search Skills",
                placeholder="Search Python, AI, Web Development..."
            )

        with col2:

            selected_category = st.selectbox(
                "Filter by Category",
                get_all_categories()
            )

        st.markdown("---")

        st.subheader("Available Skills")

        available_skills = [
            skill for skill in get_skills()
            if str(skill.get("user_email", "")).lower()
            != profile["email"].lower()
        ]

        filtered_skills = []

        for skill in available_skills:

            skill_name = str(skill.get("name", ""))
            skill_description = str(skill.get("description", ""))

            search_match = (
                search_query.lower() in skill_name.lower()
                or search_query.lower() in skill_description.lower()
            )

            category_match = (
                selected_category == "All Categories"
                or skill.get("category", "Other") == selected_category
            )

            if search_match and category_match:

                filtered_skills.append(skill)

        interested_ids = get_interested_skill_ids(
            profile["email"]
        )

        if filtered_skills:

            st.caption(
                f"{len(filtered_skills)} skill(s) found"
            )

            for skill in filtered_skills:

                with st.container(border=True):

                    st.markdown(
                        f"### ✦ {skill['name']}"
                    )

                    st.write(
                        "**Category:**",
                        skill.get("category", "Other")
                    )

                    st.write(
                        "**Experience:**",
                        skill.get("experience", "")
                    )

                    st.write(
                        "**Description:**",
                        skill.get("description", "")
                    )

                    st.write(
                        "**Provider:**",
                        next(
                            (
                                user["name"]
                                for user in users
                                if str(user.get("email", "")).lower()
                                == str(skill["user_email"]).lower()
                            ),
                            "Skill provider",
                        )
                    )

                    skill_id = skill["id"]

                    if skill_id in interested_ids:

                        st.success(
                            "You are interested in this skill."
                        )

                    else:

                        if st.button(
                            "Interested",
                            key=f"interest_{profile['email']}_{skill_id}"
                        ):

                            try:

                                save_interest(
                                    profile["email"],
                                    skill_id
                                )

                                st.success(
                                    "Interest saved successfully!"
                                )

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Unable to save interest: {error}"
                                )

        else:

            st.info(
                "No skills found. Try another search or category."
            )

        st.markdown("---")

        st.subheader("My Interested Skills")

        all_skills = get_skills()

        interested_skills = [
            skill for skill in all_skills
            if skill["id"] in interested_ids
        ]

        if interested_skills:

            for skill in interested_skills:

                st.write(
                    f"✦ **{skill['name']}** — "
                    f"{skill.get('category', 'Other')}"
                )

        else:

            st.caption(
                "You haven't saved any interested skills yet."
            )


# ==================================================
# SKILL MATCHING
# ==================================================

elif page == "Skill Matching":

    st.title("◈ Skill Matching")

    st.write(
        "Discover people who have skills you need and need skills you have."
    )

    st.markdown("---")

    if not profile:

        show_profile_required()

    else:

        st.subheader("Your Skill Profile")

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Skills You Can Teach**")

            st.write(
                ", ".join(safe_skill_list(profile.get("know", [])))
                if profile.get("know")
                else "Not added"
            )

        with col2:

            st.write("**Skills You Want to Learn**")

            st.write(
                ", ".join(safe_skill_list(profile.get("want", [])))
                if profile.get("want")
                else "Not added"
            )

        st.markdown("---")

        st.subheader("Available Matches")

        try:

            matches = find_matches(
                profile,
                get_users()
            )

            if matches:

                for person in matches:

                    with st.container(border=True):

                        st.markdown(
                            f"### ✦ {person['name']}"
                        )

                        score = max(
                            0,
                            min(100, person["compatibility_score"])
                        )

                        st.progress(score / 100)

                        st.metric(
                            "Compatibility Score",
                            f"{score}%"
                        )

                        st.write(
                            "**Can teach you:**",
                            ", ".join(person["skills_to_learn"])
                            if person["skills_to_learn"]
                            else "No matching skills"
                        )

                        st.write(
                            "**You can teach:**",
                            ", ".join(person["skills_to_teach"])
                            if person["skills_to_teach"]
                            else "No matching skills"
                        )

                        if score == 100:

                            st.success(
                                "Perfect mutual skill exchange!"
                            )

                        elif (
                            person["skills_to_learn"]
                            and person["skills_to_teach"]
                        ):

                            st.success(
                                "Mutual skill exchange opportunity."
                            )

                        else:

                            st.info("Partial skill match.")

            else:

                st.info(
                    "No matching users found. "
                    "Update your skills in My Profile."
                )

        except Exception as error:

            st.error(
                f"Matching error: {error}"
            )


# ==================================================
# LEARNING ROADMAP
# ==================================================

elif page == "Learning Roadmap":

    st.title("◈ Personalized Learning Roadmap")

    st.write(
        "Build your skills step by step with a structured learning path."
    )

    st.markdown("---")

    if not profile:

        show_profile_required()

    else:

        roadmap_options = list(ROADMAPS.keys())

        for skill in safe_skill_list(profile.get("want", [])):

            if skill not in roadmap_options:
                roadmap_options.append(skill)

        selected_skill = st.selectbox(
            "Choose Your Learning Skill",
            roadmap_options
        )

        levels = ROADMAPS.get(
            selected_skill,
            [
                "Introduction and Fundamentals",
                "Basic Concepts",
                "Core Skills",
                "Intermediate Learning",
                "Practical Application",
                "Mini Project"
            ]
        )

        st.markdown("---")

        st.subheader(
            f"Your {selected_skill} Roadmap"
        )

        completed = get_roadmap_progress(
            profile["email"]
        ).get(selected_skill, [])

        completed = [
            int(index)
            for index in completed
            if str(index).isdigit()
            and 0 <= int(index) < len(levels)
        ]

        for index, level in enumerate(levels):

            checkbox_key = (
                f"roadmap_{profile['email']}_"
                f"{selected_skill}_{index}"
            )

            if checkbox_key not in st.session_state:

                st.session_state[checkbox_key] = (
                    index in completed
                )

            st.checkbox(
                f"Level {index + 1} - {level}",
                key=checkbox_key,
                on_change=update_roadmap_checkbox,
                args=(
                    profile["email"],
                    selected_skill,
                    index,
                    checkbox_key
                )
            )

        completed = get_roadmap_progress(
            profile["email"]
        ).get(selected_skill, [])

        completed = [
            int(index)
            for index in completed
            if str(index).isdigit()
            and 0 <= int(index) < len(levels)
        ]

        st.markdown("---")

        progress = len(completed) / len(levels)

        st.progress(progress)

        st.metric(
            "Learning Progress",
            f"{len(completed)} / {len(levels)} Levels Completed"
        )

        if len(completed) == len(levels):

            st.success(
                "Congratulations! You completed this learning roadmap!"
            )

        else:

            st.info(
                "Keep learning! Complete the remaining levels."
            )


# ==================================================
# ANALYTICS
# ==================================================


elif page == "Analytics":

    st.title("◈ Platform Analytics")

    st.write(
        "Explore your skill exchange activity and learning progress."
    )

    st.markdown("---")

    if not profile:

        show_profile_required()

    else:

        try:

            user_email = profile["email"].strip().lower()

            # ==========================================
            # 1. DATABASE ANALYTICS
            # ==========================================

            analytics = get_user_analytics(user_email)

            total_offered = analytics.get("total_skills", 0)
            total_interested = analytics.get("total_interests", 0)
            completed_levels = analytics.get("completed_levels", 0)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Skills Offered",
                    total_offered
                )

            with col2:
                st.metric(
                    "Interested Skills",
                    total_interested
                )

            with col3:
                st.metric(
                    "Completed Roadmap Levels",
                    completed_levels
                )

            st.markdown("---")

            # ==========================================
            # 2. SKILL CATEGORY DISTRIBUTION
            # ==========================================

            st.subheader("Skill Category Distribution")

            offered_skills = get_user_skills(user_email)

            if offered_skills:

                category_data = {}

                for skill in offered_skills:

                    category = (
                        skill.get("category") or "Other"
                    )

                    category_data[category] = (
                        category_data.get(category, 0) + 1
                    )

                chart_data = pd.DataFrame(
                    {
                        "Category": list(category_data.keys()),
                        "Skills": list(category_data.values())
                    }
                )

                st.bar_chart(
                    chart_data.set_index("Category"),
                    height=350
                )

                st.markdown("### Category Details")

                for category, count in category_data.items():

                    st.write(
                        f"**{category}:** {count} skills"
                    )

            else:

                st.info(
                    "Add skills in Offer a Skill page to view category analytics."
                )

            st.markdown("---")

            # ==========================================
            # 3. LEARNING PROGRESS
            # ==========================================

            st.subheader("Learning Progress")

            roadmap_progress = get_roadmap_progress(
                user_email
            )

            if roadmap_progress:

                for skill, completed in roadmap_progress.items():

                    roadmap = ROADMAPS.get(
                        skill,
                        [
                            "Level 1",
                            "Level 2",
                            "Level 3",
                            "Level 4",
                            "Level 5",
                            "Level 6"
                        ]
                    )

                    total = len(roadmap)

                    if total == 0:
                        continue

                    valid_completed = [
                        index for index in completed
                        if isinstance(index, int)
                        and 0 <= index < total
                    ]

                    completed_count = len(
                        set(valid_completed)
                    )

                    progress = completed_count / total

                    st.write(f"**{skill}**")

                    st.progress(progress)

                    st.caption(
                        f"{completed_count} of {total} levels completed"
                    )

            else:

                st.info(
                    "Start a learning roadmap to track your progress."
                )

            st.markdown("---")

            # ==========================================
            # 4. ACTIVITY SUMMARY
            # ==========================================

            st.subheader("Activity Summary")

            summary_col1, summary_col2 = st.columns(2)

            with summary_col1:

                st.write("**Total Skills Offered**")
                st.write(total_offered)

                st.write("**Total Interested Skills**")
                st.write(total_interested)

            with summary_col2:

                st.write("**Completed Roadmap Levels**")
                st.write(completed_levels)

                st.write("**Skill Categories**")
                st.write(
                    len(category_data)
                    if offered_skills else 0
                )

        except Exception as error:

            st.error(
                f"Analytics error: {error}"
            )

            st.exception(error)

# ==================================================
# ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.title("◈ About Skill Exchange Platform")

    st.write(
        "An intelligent platform designed to connect learners "
        "through peer-to-peer skill sharing."
    )

    st.markdown("---")

    st.subheader("Project Overview")

    st.write("""
    The AI-Based Skill Exchange Platform is a web application
    that enables individuals to exchange knowledge and learn
    new skills.

    Users can share their existing skills, discover skills
    offered by others, identify compatible learning partners,
    and follow structured learning roadmaps.
    """)

    st.markdown("---")

    st.subheader("Problem Statement")

    st.write("""
    Traditional learning platforms often involve high course
    fees. Many skilled individuals also lack a structured
    platform to share their knowledge and learn from others.
    """)

    st.markdown("---")

    st.subheader("Proposed Solution")

    st.write("""
    Our platform provides a peer-to-peer skill exchange
    environment where users can:

    - Share their existing skills.
    - Discover skills offered by other learners.
    - Find compatible skill exchange partners.
    - Calculate mutual skill compatibility.
    - Follow structured learning roadmaps.
    - Track their learning progress.
    """)

    st.markdown("---")

    st.subheader("Key Features")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### ◈ User Profiles")
        st.write(
            "Create and manage personal learning profiles."
        )

        st.markdown("### ◈ Skill Discovery")
        st.write(
            "Search and explore available skills."
        )

        st.markdown("### ◈ Skill Matching")
        st.write(
            "Identify compatible learning partners."
        )

    with col2:

        st.markdown("### ◈ Skill Sharing")
        st.write(
            "Offer knowledge and skills to other learners."
        )

        st.markdown("### ◈ Learning Roadmaps")
        st.write(
            "Follow structured six-level learning paths."
        )

        st.markdown("### ◈ Analytics")
        st.write(
            "Monitor skill activity and learning progress."
        )

    st.markdown("---")

    st.subheader("Technology Stack")

    tech1, tech2, tech3 = st.columns(3)

    with tech1:

        st.markdown("### Python")
        st.caption("Programming Language")

    with tech2:

        st.markdown("### Streamlit")
        st.caption("Web Application Framework")

    with tech3:

        st.markdown("### SQLite")
        st.caption("Database Management")

    st.markdown("---")

    st.subheader("Project Objectives")

    st.write("""
    1. Make skill learning more accessible.
    2. Encourage peer-to-peer knowledge sharing.
    3. Develop a mutual compatibility matching system.
    4. Provide structured learning roadmaps.
    5. Monitor individual learning progress.
    """)

    st.markdown("---")

    st.caption(
        "AI-Based Skill Exchange Platform | College Semester Project"
    )
