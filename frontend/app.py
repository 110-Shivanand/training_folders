"""
Streamlit frontend for the FastAPI OAuth2 demo.

Pages:
  🔐 Login      — get a token using username/password
  👤 My Profile — call GET /users/me with the stored token
  📦 My Items   — call GET /items with the stored token
  🚪 Logout     — clear the token from session state
"""

import requests
import streamlit as st

API_BASE = "http://localhost:8000"

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="FastAPI OAuth2 Demo",
    page_icon="🔐",
    layout="centered",
)

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------

if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def auth_headers() -> dict:
    return {"Authorization": f"Bearer {st.session_state.token}"}


def api_get(path: str):
    """Make an authenticated GET request; return (data, error_msg)."""
    try:
        r = requests.get(f"{API_BASE}{path}", headers=auth_headers(), timeout=5)
        if r.status_code == 200:
            return r.json(), None
        return None, r.json().get("detail", r.text)
    except requests.exceptions.ConnectionError:
        return None, "Cannot reach the API. Is the backend running on port 8000?"


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------

st.sidebar.title("🔐 OAuth2 Demo")

if st.session_state.token:
    st.sidebar.success(f"Logged in as **{st.session_state.username}**")
    page = st.sidebar.radio(
        "Navigate",
        ["👤 My Profile", "📦 My Items", "🚪 Logout"],
    )
else:
    st.sidebar.info("Not logged in")
    page = "🔐 Login"

st.sidebar.markdown("---")
st.sidebar.caption("Demo credentials")
st.sidebar.code("username: alice\npassword: secret\n\nusername: bob\npassword: secret")

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

# ── Login ──────────────────────────────────────────────────────────────────
if page == "🔐 Login":
    st.title("🔐 Login")
    st.markdown(
        "Enter your credentials to obtain a **JWT access token** from the FastAPI backend."
    )

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="alice")
        password = st.text_input("Password", type="password", placeholder="secret")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        if not username or not password:
            st.error("Please enter both username and password.")
        else:
            with st.spinner("Authenticating…"):
                try:
                    resp = requests.post(
                        f"{API_BASE}/token",
                        data={"username": username, "password": password},
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        st.session_state.token = data["access_token"]
                        st.session_state.username = username
                        st.success(f"Welcome, **{username}**! Token received.")
                        st.rerun()
                    else:
                        detail = resp.json().get("detail", resp.text)
                        st.error(f"Login failed: {detail}")
                except requests.exceptions.ConnectionError:
                    st.error(
                        "Cannot reach the API. Make sure the backend is running:\n\n"
                        "```\nuvicorn main:app --reload\n```"
                    )

    # Show raw token (for educational purposes)
    if st.session_state.token:
        with st.expander("🔍 Inspect raw JWT token"):
            st.code(st.session_state.token, language="text")
            st.caption(
                "Paste this into [jwt.io](https://jwt.io) to decode the payload."
            )

# ── My Profile ─────────────────────────────────────────────────────────────
elif page == "👤 My Profile":
    st.title("👤 My Profile")
    st.markdown("Calls `GET /users/me` with your Bearer token.")

    data, err = api_get("/users/me")
    if err:
        st.error(f"Error: {err}")
    else:
        col1, col2 = st.columns(2)
        col1.metric("Username", data["username"])
        col2.metric("Email", data["email"] or "—")
        st.write("**Full name:**", data.get("full_name") or "—")
        st.write("**Account active:**", not data.get("disabled", False))

        with st.expander("Raw JSON response"):
            st.json(data)

# ── My Items ───────────────────────────────────────────────────────────────
elif page == "📦 My Items":
    st.title("📦 My Items")
    st.markdown("Calls `GET /items` — a protected endpoint that returns your items.")

    data, err = api_get("/items")
    if err:
        st.error(f"Error: {err}")
    else:
        st.success(f"Retrieved {len(data)} items.")
        for item in data:
            with st.container(border=True):
                c1, c2, c3 = st.columns(3)
                c1.write(f"**ID:** {item['id']}")
                c2.write(f"**Name:** {item['name']}")
                c3.write(f"**Owner:** {item['owner']}")

        with st.expander("Raw JSON response"):
            st.json(data)

# ── Logout ─────────────────────────────────────────────────────────────────
elif page == "🚪 Logout":
    st.title("🚪 Logout")
    st.warning(
        f"You are currently logged in as **{st.session_state.username}**. "
        "Logging out will clear your token from this session."
    )
    if st.button("Confirm Logout", type="primary", use_container_width=True):
        st.session_state.token = None
        st.session_state.username = None
        st.success("Logged out. Redirecting to login…")
        st.rerun()

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "FastAPI OAuth2 + Streamlit demo · "
    "[API Docs](http://localhost:8000/docs) · "
    "[Redoc](http://localhost:8000/redoc)"
)
