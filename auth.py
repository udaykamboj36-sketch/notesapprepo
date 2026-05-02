"""
auth.py - Authentication logic: signup, login, logout, session management
"""

import hashlib
import streamlit as st
from database import user_exists, create_user, get_user, seed_sample_data


def hash_password(password: str) -> str:
    """Return SHA-256 hash of the password."""
    return hashlib.sha256(password.encode()).hexdigest()


def is_logged_in() -> bool:
    """Check if a user is currently logged in via session state."""
    return st.session_state.get("logged_in", False)


def get_current_user() -> dict | None:
    """Return the current logged-in user dict or None."""
    if is_logged_in():
        return {
            "id": st.session_state.get("user_id"),
            "username": st.session_state.get("username"),
        }
    return None


def login_user(username: str, password: str) -> tuple[bool, str]:
    """
    Attempt to log in a user.
    Returns (success: bool, message: str)
    """
    if not username or not password:
        return False, "Please fill in all fields."

    user = get_user(username)
    if not user:
        return False, "Username not found."

    if user["password"] != hash_password(password):
        return False, "Incorrect password."

    # Set session state
    st.session_state["logged_in"] = True
    st.session_state["user_id"] = user["id"]
    st.session_state["username"] = user["username"]
    return True, f"Welcome back, {username}!"


def signup_user(username: str, password: str, confirm_password: str) -> tuple[bool, str]:
    """
    Register a new user.
    Returns (success: bool, message: str)
    """
    if not username or not password or not confirm_password:
        return False, "Please fill in all fields."

    if len(username) < 3:
        return False, "Username must be at least 3 characters."

    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    if password != confirm_password:
        return False, "Passwords do not match."

    if user_exists(username):
        return False, "Username already taken. Please choose another."

    hashed = hash_password(password)
    user_id = create_user(username, hashed)

    # Seed sample data for first-time users
    seed_sample_data(user_id)

    # Auto-login after signup
    st.session_state["logged_in"] = True
    st.session_state["user_id"] = user_id
    st.session_state["username"] = username
    return True, f"Account created! Welcome, {username}!"


def logout_user():
    """Clear session state to log out the user."""
    for key in ["logged_in", "user_id", "username", "current_page",
                "edit_note_id", "view_note_id"]:
        st.session_state.pop(key, None)
