import unittest

from streamlit.testing.v1 import AppTest


class AuthTests(unittest.TestCase):
    def test_sign_in_stores_normalized_account_email(self):
        app = AppTest.from_string("""
from types import SimpleNamespace
import streamlit as st
from modules.auth import render_auth_page

class FakeAuth:
    def sign_in_with_password(self, credentials):
        return SimpleNamespace(
            user=SimpleNamespace(email=" Learner@Example.Test ")
        )

    def sign_up(self, credentials):
        raise AssertionError("Sign up should not be called")

render_auth_page(SimpleNamespace(auth=FakeAuth()))
""").run()

        app.text_input[0].set_value("learner@example.test")
        app.text_input[1].set_value("password123")
        next(button for button in app.button if button.label == "Sign In").click()
        app.run()

        self.assertFalse(app.exception)
        self.assertEqual(
            app.session_state["authenticated_email"],
            "learner@example.test",
        )

    def test_sign_in_displays_supabase_auth_error(self):
        app = AppTest.from_string("""
from types import SimpleNamespace
import streamlit as st
from modules.auth import render_auth_page
from supabase_auth.errors import AuthApiError

class FakeAuth:
    def sign_in_with_password(self, credentials):
        raise AuthApiError("Invalid credentials", 400, None)

    def sign_up(self, credentials):
        raise AssertionError("Sign up should not be called")

render_auth_page(SimpleNamespace(auth=FakeAuth()))
""").run()

        app.text_input[0].set_value("learner@example.test")
        app.text_input[1].set_value("wrong-password")
        next(button for button in app.button if button.label == "Sign In").click()
        app.run()

        self.assertFalse(app.exception)
        self.assertIn(
            "Sign in failed: Invalid credentials",
            [element.value for element in app.error],
        )

    def test_signup_validation_prevents_invalid_request(self):
        app = AppTest.from_string("""
from types import SimpleNamespace
from modules.auth import render_auth_page

class FakeAuth:
    def sign_in_with_password(self, credentials):
        raise AssertionError("Sign in should not be called")

    def sign_up(self, credentials):
        raise AssertionError("Invalid signup must not call Supabase")

render_auth_page(SimpleNamespace(auth=FakeAuth()))
""").run()

        app.text_input[2].set_value("learner@example.test")
        app.text_input[3].set_value("short")
        app.text_input[4].set_value("short")
        next(
            button for button in app.button
            if button.label == "Create Account"
        ).click()
        app.run()

        self.assertFalse(app.exception)
        self.assertIn(
            "Use a password with at least 8 characters.",
            [element.value for element in app.error],
        )

    def test_signup_stores_email_when_supabase_returns_a_session(self):
        app = AppTest.from_string("""
from types import SimpleNamespace
from modules.auth import render_auth_page

class FakeAuth:
    def sign_in_with_password(self, credentials):
        raise AssertionError("Sign in should not be called")

    def sign_up(self, credentials):
        return SimpleNamespace(
            session=object(),
            user=SimpleNamespace(email=credentials["email"]),
        )

render_auth_page(SimpleNamespace(auth=FakeAuth()))
""").run()

        app.text_input[2].set_value(" Learner@Example.Test ")
        app.text_input[3].set_value("password123")
        app.text_input[4].set_value("password123")
        next(
            button for button in app.button
            if button.label == "Create Account"
        ).click()
        app.run()

        self.assertFalse(app.exception)
        self.assertEqual(
            app.session_state["authenticated_email"],
            "learner@example.test",
        )

    def test_signup_prompts_for_email_verification_without_session(self):
        app = AppTest.from_string("""
from types import SimpleNamespace
from modules.auth import render_auth_page

class FakeAuth:
    def sign_in_with_password(self, credentials):
        raise AssertionError("Sign in should not be called")

    def sign_up(self, credentials):
        return SimpleNamespace(
            session=None,
            user=SimpleNamespace(email=credentials["email"]),
        )

render_auth_page(SimpleNamespace(auth=FakeAuth()))
""").run()

        app.text_input[2].set_value("learner@example.test")
        app.text_input[3].set_value("password123")
        app.text_input[4].set_value("password123")
        next(
            button for button in app.button
            if button.label == "Create Account"
        ).click()
        app.run()

        self.assertFalse(app.exception)
        self.assertIn(
            "Account created. Verify your email, then sign in.",
            [element.value for element in app.success],
        )
        self.assertNotIn("authenticated_email", app.session_state)


if __name__ == "__main__":
    unittest.main()
