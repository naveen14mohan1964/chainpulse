"""
Authentication & Access Control Module for ChainPulse SCM
Handles password hashing, session state, role-based authorization,
and modern login interface with 1-click evaluator demo logins.
"""
import streamlit as st
import hashlib
import os

# Predefined authorized users (Username -> Role, Hashed Password, Full Name)
# Salted SHA-256 for secure, zero-dependency password verification
def _hash_pw(password: str) -> str:
    return hashlib.sha256(f"chainpulse_salt_2026_{password}".encode()).hexdigest()

USERS = {
    "admin": {
        "name": "Naveenkumar Mohankumar",
        "role": "Chief Supply Chain Officer (Admin)",
        "password_hash": _hash_pw("psiog2026"),
        "avatar": "👨‍💼"
    },
    "planner": {
        "name": "Priya Sharma",
        "role": "Senior Demand & Inventory Planner",
        "password_hash": _hash_pw("planner123"),
        "avatar": "👩‍💻"
    },
    "analyst": {
        "name": "Rahul Verma",
        "role": "Logistics & Supplier Risk Analyst",
        "password_hash": _hash_pw("analyst123"),
        "avatar": "👨‍🔬"
    }
}


def authenticate_user(username: str, password: str) -> bool:
    """Verifies username and password against credentials."""
    username = username.strip().lower()
    if username in USERS:
        if USERS[username]["password_hash"] == _hash_pw(password):
            return True
    return False


def login(username: str, role: str, name: str, avatar: str):
    """Sets authenticated session state."""
    st.session_state['authenticated'] = True
    st.session_state['username'] = username
    st.session_state['role'] = role
    st.session_state['name'] = name
    st.session_state['avatar'] = avatar


def logout():
    """Clears authentication session state."""
    st.session_state['authenticated'] = False
    st.session_state.pop('username', None)
    st.session_state.pop('role', None)
    st.session_state.pop('name', None)
    st.session_state.pop('avatar', None)
    st.session_state.pop('insights', None)
    st.rerun()


def is_authenticated() -> bool:
    """Checks if current session is authenticated."""
    return st.session_state.get('authenticated', False)


def render_login_page():
    """Renders a sleek, modern login portal."""
    st.markdown("""
    <style>
        .login-card {
            background: #FFFFFF;
            padding: 2.5rem;
            border-radius: 12px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01);
            border: 1px solid #E2E8F0;
            max-width: 520px;
            margin: 2rem auto;
        }
        .login-title {
            font-size: 1.8rem;
            font-weight: 800;
            color: #0F172A;
            text-align: center;
            margin-bottom: 0.2rem;
        }
        .login-subtitle {
            font-size: 0.95rem;
            color: #64748B;
            text-align: center;
            margin-bottom: 1.8rem;
        }
        .demo-box {
            background-color: #F8FAFC;
            border: 1px dashed #CBD5E1;
            border-radius: 8px;
            padding: 1rem;
            margin-top: 1.5rem;
        }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.markdown('<div style="text-align:center; font-size:3rem; margin-bottom:0.5rem;">📦</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-title">ChainPulse SCM</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-subtitle">Intelligent Supply Chain Management Portal · Impact pSiddhi 3.0</div>', unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            username_input = st.text_input("Username / Email", placeholder="e.g. admin or planner")
            password_input = st.text_input("Password", type="password", placeholder="••••••••")
            submit_btn = st.form_submit_button("🔐 Secure Sign In", use_container_width=True, type="primary")

            if submit_btn:
                if authenticate_user(username_input, password_input):
                    user_data = USERS[username_input.strip().lower()]
                    login(username_input.strip().lower(), user_data['role'], user_data['name'], user_data['avatar'])
                    st.success(f"Welcome back, {user_data['name']}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Please try again or use a 1-Click Demo Login below.")

        st.markdown('<div class="demo-box">', unsafe_allow_html=True)
        st.markdown("**⚡ 1-Click Evaluator Quick Logins:**")
        
        c_a, c_b, c_c = st.columns(3)
        with c_a:
            if st.button("👨‍💼 Admin\n(Naveen)", use_container_width=True, help="Role: Chief Supply Chain Officer"):
                u = USERS["admin"]
                login("admin", u["role"], u["name"], u["avatar"])
                st.rerun()
        with c_b:
            if st.button("👩‍💻 Planner\n(Priya)", use_container_width=True, help="Role: Senior Inventory Planner"):
                u = USERS["planner"]
                login("planner", u["role"], u["name"], u["avatar"])
                st.rerun()
        with c_c:
            if st.button("👨‍🔬 Analyst\n(Rahul)", use_container_width=True, help="Role: Logistics Risk Analyst"):
                u = USERS["analyst"]
                login("analyst", u["role"], u["name"], u["avatar"])
                st.rerun()

        st.caption("Credentials: `admin` / `psiog2026` · `planner` / `planner123` · `analyst` / `analyst123`")
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def render_user_sidebar():
    """Renders the user profile card and logout button in sidebar."""
    if is_authenticated():
        name = st.session_state.get('name', 'User')
        role = st.session_state.get('role', 'Operator')
        avatar = st.session_state.get('avatar', '👤')

        st.sidebar.markdown(f"""
        <div style="background-color: #F1F5F9; border-radius: 8px; padding: 0.75rem; margin-bottom: 1rem; border: 1px solid #E2E8F0;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <div style="font-size: 1.6rem;">{avatar}</div>
                <div>
                    <div style="font-weight: 700; color: #1E293B; font-size: 0.95rem;">{name}</div>
                    <div style="color: #64748B; font-size: 0.75rem;">{role}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.sidebar.button("🚪 Log Out", use_container_width=True):
            logout()
