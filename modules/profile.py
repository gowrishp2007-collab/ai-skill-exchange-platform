
import streamlit as st
from modules.database import save_user


def profile_form():

    st.subheader("Create Your Profile")

    name = st.text_input("Enter Your Name")
    email = st.text_input("Enter Your Email")

    know = st.text_input(
        "Skills You Know",
        placeholder="Python, HTML, CSS"
    )

    want = st.text_input(
        "Skills You Want to Learn",
        placeholder="Java, SQL, Design"
    )

    if st.button("Save Profile"):

        if not name.strip() or not email.strip():
            st.error("Please enter your name and email.")

        elif "@" not in email or "." not in email:
            st.error("Please enter a valid email address.")

        else:
            user = {
                "name": name.strip(),
                "email": email.strip().lower(),
                "know": [s.strip() for s in know.split(",") if s.strip()],
                "want": [s.strip() for s in want.split(",") if s.strip()]
            }

            saved = save_user(user)

            if saved:
                st.session_state["profile_data"] = user

                st.markdown("""
                <div style="
                    background-color:#dcfce7;
                    color:#166534;
                    padding:15px;
                    border-radius:8px;
                    font-weight:bold;">
                    ✅ Profile saved to database successfully!
                </div>
                """, unsafe_allow_html=True)

            else:
                st.error("This email is already registered.")

    return st.session_state.get("profile_data")
