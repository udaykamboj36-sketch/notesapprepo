"""
app.py - NoteFlow Lite | Main Streamlit Application Entry Point
Run: streamlit run app.py
"""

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

APP_VERSION = "v1.0.1"  # हर deploy पर बदलना

st.markdown(f"""
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# Custom CSS - Clean Modern UI
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hide Streamlit branding ── */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}

[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* ── App background ── */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 900px;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.1);
    background: rgba(255,255,255,0.05);
    color: #e2e8f0;
    font-weight: 500;
    font-size: 0.82rem;
    transition: all 0.2s ease;
    padding: 0.4rem 0.75rem;
}
.stButton > button:hover {
    background: rgba(79, 142, 247, 0.2);
    border-color: #4f8ef7;
    color: #4f8ef7;
}

/* ── Text inputs ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 8px;
    color: #e2e8f0;
}

/* ── Form submit button ── */
.stForm [data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #4f8ef7, #7c3aed);
    border: none;
    color: white;
    font-weight: 600;
    padding: 0.5rem 1.5rem;
    border-radius: 8px;
}
.stForm [data-testid="stFormSubmitButton"] > button:hover {
    opacity: 0.9;
    color: white;
}

/* ── Cards ── */
div[data-testid="stHorizontalBlock"] {
    gap: 0.5rem;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.03);
    border-radius: 10px;
    padding: 12px 16px;
    border: 1px solid rgba(255,255,255,0.08);
}

/* ── Divider ── */
hr {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.08);
    margin: 1rem 0;
}

/* ── Sidebar nav buttons ── */
.sidebar-nav-btn {
    width: 100%;
    text-align: left;
    padding: 10px 14px;
    border-radius: 8px;
    margin: 2px 0;
    cursor: pointer;
    background: transparent;
    border: none;
    color: #e2e8f0;
    font-size: 0.95rem;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# Initialize DB
# ─────────────────────────────────────────────────────────────
init_db()


# ─────────────────────────────────────────────────────────────
# Auth Pages
# ─────────────────────────────────────────────────────────────
def render_login_page():
    """Render the login/signup page."""
    col_left, col_center, col_right = st.columns([1, 2, 1])
    with col_center:
        st.markdown("""
        <div style="text-align:center; padding: 2rem 0 1.5rem;">
            <div style="font-size:3rem;">📝</div>
            <h1 style="font-size:2rem; font-weight:700; margin:0;">NoteFlow Lite</h1>
            <p style="color:#888; margin-top:4px;">Your smart notes companion</p>
        </div>
        """, unsafe_allow_html=True)

        tab_login, tab_signup = st.tabs(["🔐 Login", "🆕 Sign Up"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Login →", use_container_width=True)
                if submitted:
                    success, msg = login_user(username, password)
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_signup:
            with st.form("signup_form"):
                new_username = st.text_input("Username", placeholder="Choose a username (min 3 chars)")
                new_password = st.text_input("Password", type="password", placeholder="Choose a password (min 6 chars)")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat your password")
                submitted = st.form_submit_button("Create Account →", use_container_width=True)
                if submitted:
                    success, msg = signup_user(new_username, new_password, confirm_password)
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        st.markdown("""
        <p style="text-align:center; color:#555; font-size:0.8rem; margin-top:2rem;">
            🔒 Passwords are hashed. Data stored locally in SQLite.
        </p>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────
def render_sidebar(user: dict):
    """Render the sidebar navigation."""
    with st.sidebar:
        # User info
        st.markdown(f"""
        <div style="padding:16px 12px; border-bottom:1px solid rgba(255,255,255,0.1); margin-bottom:8px;">
            <div style="font-size:1.5rem; text-align:center;">👤</div>
            <div style="text-align:center; font-weight:600; font-size:1rem;">{user['username']}</div>
            <div style="text-align:center; font-size:0.75rem; color:#888;">Logged in</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 🗂 Navigation")

        nav_items = [
            ("🏠", "Home", "Home"),
            ("➕", "Add Note", "Add Note"),
            ("🏷️", "Categories", "Categories"),
        ]

        current_page = st.session_state.get("current_page", "Home")

        for icon, label, page_key in nav_items:
            is_active = current_page == page_key
            style = "background:rgba(79,142,247,0.15); border:1px solid rgba(79,142,247,0.3);" if is_active else ""
            if st.button(
                f"{icon}  {label}",
                key=f"nav_{page_key}",
                use_container_width=True,
            ):
                st.session_state["current_page"] = page_key
                st.session_state.pop("edit_note_id", None)
                st.session_state.pop("view_note_id", None)
                st.rerun()

        st.markdown("---")

        # Quick stats
        from database import get_notes
        all_notes = get_notes(user["id"])
        pinned_count = sum(1 for n in all_notes if n["is_pinned"])
        st.markdown(f"📊 **{len(all_notes)}** notes · **{pinned_count}** pinned")

        st.markdown("---")

        # Logout
        if st.button("🚪  Logout", use_container_width=True):
            logout_user()
            st.rerun()

        st.markdown("""
        <div style="margin-top:auto; padding:12px; font-size:0.7rem; color:#444; text-align:center;">
            NoteFlow Lite v1.0<br>Built with Streamlit
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# Home Page
# ─────────────────────────────────────────────────────────────
def render_home_page(user: dict):
    """Render the main notes dashboard."""
    user_id = user["id"]

    st.markdown(f"## 🏠 My Notes")

    # ── Search & Filter bar ──
    col1, col2, col3 = st.columns([3, 2, 1])

    with col1:
        search = st.text_input(
            "🔍 Search",
            placeholder="Search by title or content...",
            label_visibility="collapsed"
        )
    with col2:
        categories = ["All"] + get_categories(user_id)
        filter_cat = st.selectbox(
            "Category filter",
            options=categories,
            label_visibility="collapsed"
        )
    with col3:
        pinned_only = st.checkbox("📌 Pinned", value=False)

    st.markdown("---")

    # ── Stats row ──
    from database import get_notes
    all_notes = get_notes(user_id)
    checklist_notes = sum(1 for n in all_notes if n["is_checklist"])
    pinned_count = sum(1 for n in all_notes if n["is_pinned"])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📝 Total", len(all_notes))
    m2.metric("📌 Pinned", pinned_count)
    m3.metric("☑️ Checklists", checklist_notes)
    m4.metric("🏷️ Categories", len(get_categories(user_id)))

    st.markdown("---")

    # ── Notes list ──
    render_notes_list(user_id, search=search, category=filter_cat, pinned_only=pinned_only)


# ─────────────────────────────────────────────────────────────
# Categories Page
# ─────────────────────────────────────────────────────────────
def render_categories_page(user: dict):
    """Render the category management page."""
    user_id = user["id"]
    st.markdown("## 🏷️ Manage Categories")

    categories = get_categories(user_id)

    if not categories:
        st.info("No categories yet. Add some below!")
    else:
        st.markdown("### Current Categories")
        for cat in categories:
            col1, col2, col3 = st.columns([1, 5, 2])
            with col1:
                st.markdown(category_emoji(cat))
            with col2:
                st.markdown(f"**{cat}**")
            with col3:
                default_cats = {"Work", "Study", "Personal"}
                if cat not in default_cats:
                    if st.button("🗑 Delete", key=f"delcat_{cat}", use_container_width=True):
                        delete_category(user_id, cat)
                        st.success(f"Category '{cat}' deleted.")
                        st.rerun()
                else:
                    st.caption("(default)")

    st.markdown("---")
    st.markdown("### ➕ Add New Category")

    with st.form("add_category_form", clear_on_submit=True):
        new_cat = st.text_input("Category Name", placeholder="e.g. Health, Finance, Ideas...")
        submitted = st.form_submit_button("Add Category", use_container_width=True)
        if submitted:
            if not new_cat.strip():
                st.error("Category name cannot be empty.")
            elif len(new_cat.strip()) > 50:
                st.error("Category name too long (max 50 chars).")
            else:
                added = add_category(user_id, new_cat.strip())
                if added:
                    st.success(f"✅ Category **{new_cat.strip()}** added!")
                    st.rerun()
                else:
                    st.warning("Category already exists.")


# ─────────────────────────────────────────────────────────────
# Main App Router
# ─────────────────────────────────────────────────────────────
def main():
    """Main entry point - routes between auth and app pages."""
    if not is_logged_in():
        render_login_page()
        return

    user = get_current_user()
    render_sidebar(user)

    # Determine current page
    current_page = st.session_state.get("current_page", "Home")

    # Handle dynamic pages set via session
    if current_page == "View Note":
        note_id = st.session_state.get("view_note_id")
        if note_id:
            render_view_note(note_id)
        else:
            st.session_state["current_page"] = "Home"
            st.rerun()

    elif current_page == "Edit Note":
        note_id = st.session_state.get("edit_note_id")
        if note_id:
            render_edit_note_form(note_id, user["id"])
        else:
            st.session_state["current_page"] = "Home"
            st.rerun()

    elif current_page == "Add Note":
        render_add_note_form(user["id"])

    elif current_page == "Categories":
        render_categories_page(user)

    else:  # Default: Home
        render_home_page(user)


if __name__ == "__main__":
    main()
