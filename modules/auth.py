import streamlit as st
from supabase import create_client
from supabase_auth.errors import AuthApiError


def get_supabase_auth_client(url, publishable_key):
    client = st.session_state.get("_supabase_auth_client")
    config = (url, publishable_key)

    if client is None or st.session_state.get("_supabase_auth_config") != config:
        client = create_client(url, publishable_key)
        st.session_state["_supabase_auth_client"] = client
        st.session_state["_supabase_auth_config"] = config

    return client


def get_authenticated_email():
    email = st.session_state.get("authenticated_email")
    return email.strip().lower() if email else None


def clear_auth_session():
    for key in (
        "_supabase_auth_client",
        "_supabase_auth_config",
        "authenticated_email",
        "current_email",
    ):
        st.session_state.pop(key, None)


def render_auth_page(client):
    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ INTELLIGENT SKILL NETWORK</div>
        <div class="hero-title">Welcome to Skill Exchange</div>
        <div class="hero-text">
            Sign in or create an account to access your learning profile.
        </div>
    </div>
    """, unsafe_allow_html=True)

    sign_in_tab, create_account_tab = st.tabs(
        ["Sign In", "Create Account"]
    )

    with sign_in_tab:
        with st.form("sign_in_form"):
            email = st.text_input("Email", key="sign_in_email")
            password = st.text_input(
                "Password",
                type="password",
                key="sign_in_password",
            )
            submitted = st.form_submit_button("Sign In")

        if submitted:
            if not email.strip() or not password:
                st.error("Enter your email and password.")
            else:
                try:
                    response = client.auth.sign_in_with_password({
                        "email": email.strip().lower(),
                        "password": password,
                    })
                except AuthApiError as error:
                    st.error(f"Sign in failed: {error.message}")
                else:
                    if not response.user or not response.user.email:
                        st.error("Sign in did not return an account email.")
                    else:
                        st.session_state["authenticated_email"] = (
                            response.user.email.strip().lower()
                        )
                        st.rerun()

    with create_account_tab:
        with st.form("create_account_form"):
            email = st.text_input("Email", key="create_account_email")
            password = st.text_input(
                "Password",
                type="password",
                key="create_account_password",
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="confirm_account_password",
            )
            submitted = st.form_submit_button("Create Account")

        if submitted:
            normalized_email = email.strip().lower()

            if "@" not in normalized_email or "." not in normalized_email:
                st.error("Enter a valid email address.")
            elif len(password) < 8:
                st.error("Use a password with at least 8 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    response = client.auth.sign_up({
                        "email": normalized_email,
                        "password": password,
                    })
                except AuthApiError as error:
                    st.error(f"Account creation failed: {error.message}")
                else:
                    if response.session and response.user and response.user.email:
                        st.session_state["authenticated_email"] = (
                            response.user.email.strip().lower()
                        )
                        st.rerun()
                    else:
                        st.success(
                            "Account created. Verify your email, then sign in."
                        )
