import streamlit as st
from database import init_db
from auth import is_logged_in, login_user, signup_user, logout_user, get_current_user
from notes import (
    render_notes_list, render_add_note_form,
    render_edit_note_form, render_view_note
)
from database import get_categories, add_category, delete_category
from utils import category_emoji

# ─────────────────────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NoteFlow Lite",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# Initialize DB
# ─────────────────────────────────────────────────────────────
init_db()

# ─────────────────────────────────────────────────────────────
# Login Page
# ─────────────────────────────────────────────────────────────
def render_login_page():
    col = st.container()
    with col:
        st.markdown("## 📝 NoteFlow Lite")
        tab1, tab2 = st.tabs(["Login", "Signup"])

        with tab1:
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                success, msg = login_user(username, password)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        with tab2:
            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")
            if st.button("Signup"):
                success, msg = signup_user(new_user, new_pass, confirm)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

# ─────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────
def render_sidebar(user):
    with st.sidebar:
        st.markdown(f"👤 **{user['username']}**")
        st.markdown("---")

        if st.button("🏠 Home"):
            st.session_state["current_page"] = "Home"
            st.rerun()

        if st.button("➕ Add Note"):
            st.session_state["current_page"] = "Add Note"
            st.rerun()

        if st.button("🏷️ Categories"):
            st.session_state["current_page"] = "Categories"
            st.rerun()

        st.markdown("---")

        if st.button("🚪 Logout"):
            logout_user()
            st.rerun()

# ─────────────────────────────────────────────────────────────
# Home Page (UPDATED)
# ─────────────────────────────────────────────────────────────
def render_home_page(user):
    user_id = user["id"]

    st.markdown("## 🏠 My Notes")

    # 🔥 Quick Actions (Mobile Fix)
    st.markdown("### ⚡ Quick Actions")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("➕ Add Note", use_container_width=True):
            st.session_state["current_page"] = "Add Note"
            st.rerun()

    with col2:
        if st.button("🏷️ Categories", use_container_width=True):
            st.session_state["current_page"] = "Categories"
            st.rerun()

    st.markdown("---")

    # Search
    search = st.text_input("🔍 Search notes")

    categories = ["All"] + get_categories(user_id)
    filter_cat = st.selectbox("Category", categories)

    pinned_only = st.checkbox("📌 Pinned Only")

    st.markdown("---")

    render_notes_list(user_id, search, filter_cat, pinned_only)

# ─────────────────────────────────────────────────────────────
# Categories Page
# ─────────────────────────────────────────────────────────────
def render_categories_page(user):
    user_id = user["id"]
    st.markdown("## 🏷️ Categories")

    cats = get_categories(user_id)

    for cat in cats:
        col1, col2 = st.columns([3,1])
        with col1:
            st.write(category_emoji(cat), cat)
        with col2:
            if st.button("Delete", key=cat):
                delete_category(user_id, cat)
                st.rerun()

    st.markdown("---")

    new_cat = st.text_input("New Category")
    if st.button("Add Category"):
        add_category(user_id, new_cat)
        st.rerun()

# ─────────────────────────────────────────────────────────────
# Main Router
# ─────────────────────────────────────────────────────────────
def main():
    if not is_logged_in():
        render_login_page()
        return

    user = get_current_user()

    render_sidebar(user)

    page = st.session_state.get("current_page", "Home")

    if page == "Add Note":
        render_add_note_form(user["id"])

    elif page == "Categories":
        render_categories_page(user)

    elif page == "Edit Note":
        render_edit_note_form(st.session_state["edit_note_id"], user["id"])

    elif page == "View Note":
        render_view_note(st.session_state["view_note_id"])

    else:
        render_home_page(user)

# ─────────────────────────────────────────────────────────────
# Run App
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
