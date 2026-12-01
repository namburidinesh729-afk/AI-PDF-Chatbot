import streamlit as st
import bcrypt
import json
from datetime import datetime
from pathlib import Path

# Built-in demo accounts. New accounts are stored separately in .users.json.
DEFAULT_USERS_DB = {
    "admin": {
        "email": "admin@example.com",
        "name": "Administrator",
        "password": b"$2b$12$KALdqvOJ7iLORIsHVh4YOuqVSxnDu32hPgtgixtPFuaJPtVDMK2mC",  # admin123
        "role": "admin",
        "last_login": None
    },
    "user": {
        "email": "user@example.com",
        "name": "Regular User",
        "password": b"$2b$12$kzFdlcvy.cnLFQ1nuYVzBuKNKpR0WVzA4h1yeX7vmETzJk7udanGK",  # user123
        "role": "user",
        "last_login": None
    }
}

USER_STORE = Path(__file__).with_name(".users.json")


def load_users() -> dict:
    """Load saved users without ever storing plain-text passwords."""
    users = {username: data.copy() for username, data in DEFAULT_USERS_DB.items()}
    if not USER_STORE.exists():
        return users

    try:
        stored_users = json.loads(USER_STORE.read_text(encoding="utf-8"))
        for username, data in stored_users.items():
            password = data.get("password", "")
            if isinstance(password, str) and password.startswith("$2"):
                data["password"] = password.encode("utf-8")
                users[username] = data
    except (OSError, json.JSONDecodeError):
        pass
    return users


def save_users() -> None:
    """Persist only bcrypt password hashes for future app restarts."""
    serializable_users = {}
    for username, data in USERS_DB.items():
        serializable_users[username] = {
            **data,
            "password": data["password"].decode("utf-8"),
        }
    USER_STORE.write_text(json.dumps(serializable_users, indent=2), encoding="utf-8")


USERS_DB = load_users()

def hash_password(password: str) -> bytes:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt)

def verify_password(plain_password: str, hashed_password: bytes) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password)

def create_user(username: str, email: str, password: str, role: str = "user") -> bool:
    """Create a new user."""
    if username in USERS_DB:
        return False

    hashed = hash_password(password)
    USERS_DB[username] = {
        "email": email,
        "name": username.capitalize(),
        "password": hashed,
        "role": role,
        "last_login": None
    }
    save_users()
    return True

def authenticate_user(username: str, password: str) -> dict:
    """Authenticate user and return user data if successful."""
    user = USERS_DB.get(username)
    if user and verify_password(password, user["password"]):
        user["last_login"] = datetime.now().isoformat()
        save_users()
        return user
    return None

def is_admin(user_data: dict) -> bool:
    """Check if user has admin role."""
    return user_data and user_data.get("role") == "admin"

def has_permission(user_data: dict, required_role: str) -> bool:
    """Check if user has required role or higher."""
    if not user_data:
        return False

    user_role = user_data.get("role", "user")
    if required_role == "admin":
        return user_role == "admin"
    return True  # If not requiring admin, any logged-in user is fine

def initialize_auth():
    """Initialize authentication state."""
    if 'authentication_status' not in st.session_state:
        st.session_state.authentication_status = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_data' not in st.session_state:
        st.session_state.user_data = None
    if 'show_signup' not in st.session_state:
        st.session_state.show_signup = False

def show_login_form():
    """Show login form."""
    left, form_column, right = st.columns([1, 1.25, 1])
    with form_column:
        st.markdown("""
        <div class="login-intro">
          <div class="login-mark">✦</div>
          <h1>Study smarter, together.</h1>
          <p>Sign in to chat with your PDFs, turn ideas into notes, and prepare with confidence.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.pop("just_logged_out", False):
            st.success("You have been logged out safely.")

        with st.form("login_form"):
            username = st.text_input("Username", key="login_username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", key="login_password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)

            if submitted:
                user_data = authenticate_user(username.strip(), password)
                if user_data:
                    st.session_state.authentication_status = True
                    st.session_state.username = username.strip()
                    st.session_state.user_data = user_data
                    st.rerun()
                else:
                    st.error("Invalid username or password")
                    st.session_state.authentication_status = False

        if st.button("New here? Create an account", key="show_signup_btn", use_container_width=True):
            st.session_state.show_signup = True
            st.rerun()
        st.caption("Demo: user / user123  ·  admin / admin123")

def show_signup_form():
    """Show signup form."""
    left, form_column, right = st.columns([1, 1.25, 1])
    with form_column:
        st.markdown("<div class='login-intro'><div class='login-mark'>✦</div><h1>Create your study space.</h1><p>Your PDFs and study tools will be ready whenever you are.</p></div>", unsafe_allow_html=True)

        with st.form("signup_form"):
            username = st.text_input("Username", key="signup_username", placeholder="e.g. dinesh_123")
            email = st.text_input("Email address", key="signup_email", placeholder="you@example.com")
            password = st.text_input("Password", type="password", key="signup_password", placeholder="At least 6 characters")
            confirm_password = st.text_input("Confirm password", type="password", key="signup_confirm_password", placeholder="Enter the same password again")
            submitted = st.form_submit_button("Create account", use_container_width=True)

            if submitted:
                username = username.strip()
                if not username or not email.strip():
                    st.error("Please enter a username and email address")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters")
                elif username in USERS_DB:
                    st.error("Username already exists")
                else:
                    if create_user(username, email.strip(), password):
                        st.success("Account created successfully! Please sign in.")
                        st.session_state.show_signup = False
                        st.rerun()
                    else:
                        st.error("Failed to create account")

        if st.button("Back to sign in", key="back_to_login", use_container_width=True):
            st.session_state.show_signup = False
            st.rerun()

def logout():
    """End the session and remove the previous user's study data."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.session_state.just_logged_out = True
    st.rerun()

def check_auth(required_role: str = "user"):
    """Check if user is authenticated and has required role."""
    initialize_auth()

    if st.session_state.authentication_status is None:
        if st.session_state.show_signup:
            show_signup_form()
        else:
            show_login_form()
        return False
    elif st.session_state.authentication_status is False:
        st.error("Please login to access this page")
        show_login_form()
        return False
    elif not has_permission(st.session_state.user_data, required_role):
        st.error("You don't have permission to access this page")
        return False

    return True

def get_user_name():
    """Get logged-in user's name."""
    return st.session_state.user_data.get("name", "User")

def get_user_role():
    """Get logged-in user's role."""
    return st.session_state.user_data.get("role", "user")
