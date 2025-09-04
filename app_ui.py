# app_ui.py
import streamlit as st
import requests
import re

st.set_page_config(page_title="Wellness Chatbot", page_icon="🌿", layout="centered")

# ---------- Styling ----------
st.markdown("""
<style>
:root {
  --bg:#0f172a; --card:#0f172a; --muted:#1f2937; --text:#e5e7eb; 
  --acc:#22c55e; --warn:#f59e0b; --err:#ef4444; --title:#60a5fa; --field-bg:#0b1220;
  --input-border:#233040;
}
html, body, [class*="css"]  { background: var(--bg) !important; color: var(--text) !important; }
.block-container { padding: 2rem 1.5rem; }
.card {
  background: linear-gradient(145deg, #081021, #0b1224);
  border: 1px solid var(--input-border);
  border-radius: 14px;
  padding: 20px;
  box-shadow: 0 6px 20px rgba(0,0,0,0.45);
}

/* Titles: NO background box */
.title {
  font-weight: 800; 
  font-size: 1.5rem; 
  letter-spacing: .2px;
  color: var(--title);
  margin-bottom: 8px;
  background: none !important;
  box-shadow: none !important;
  border: none !important;
  padding: 0 !important;
}
/* Make input fields white with dark text */
    .stTextInput > div > div > input,
    .stPasswordInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        background-color: white !important;
        color: black !important;
        border: 1px solid #ccc !important;
        border-radius: 8px !important;
        padding: 8px !important;
    }
/* Change dropdown background */
    .stSelectbox > div > div > select {
        background-color: #fdfdfd !important;
    }
/* Improve button style */
    .stButton > button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 8px 16px;
        border: none;
        cursor: pointer;
    }
    .stButton > button:hover {
        background-color: #45a049;
    }
.small-muted { color: #94a3b8; font-size: 0.9rem; margin-top:6px; }
.success { color: #86efac; margin-top: 10px; }
.error { color: var(--err); margin-top: 10px; }
.row { display:flex; gap:8px; }
</style>
""", unsafe_allow_html=True)

BACKEND = "http://127.0.0.1:8000"

# ---------- Session State ----------
defaults = {
    "token": None,
    "flash_message": None,
    "login_failed": False,
    "reset_step": None,
    "reset_email": None,
    "menu_choice": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def api(method, path, **kwargs):
    url = f"{BACKEND}{path}"
    headers = kwargs.pop("headers", {})
    if st.session_state.token and "token" not in headers and "Authorization" not in headers:
        headers["token"] = st.session_state.token
    return requests.request(method, url, headers=headers, timeout=15, **kwargs)

def password_is_strong(pw: str) -> tuple[bool, str]:
    if len(pw) < 6: return False, "Password must be at least 6 characters."
    if not re.search(r"[A-Z]", pw): return False, "Add at least one uppercase letter."
    if not re.search(r"[a-z]", pw): return False, "Add at least one lowercase letter."
    if not re.search(r"[0-9]", pw): return False, "Add at least one digit."
    return True, "Good password."

# ---------- Sidebar Menu Logic ----------
if st.session_state.token:
    menu = ["Profile", "Logout"]
else:
    menu = ["Register", "Login", "Forgot Password"]

choice = st.sidebar.selectbox(
    "Menu",
    menu,
    index=menu.index(st.session_state.get("menu_choice")) if st.session_state.get("menu_choice") in menu else 0
)

# Show top flash if developer wants (kept minimal)
if st.session_state.flash_message:
    st.toast(st.session_state.flash_message)
    st.session_state.flash_message = None

# ---------- Pages ----------
if choice == "Register":
    #st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="title">Create your account</div>', unsafe_allow_html=True)

    fn = st.text_input("Full Name", key="reg_fn")
    em = st.text_input("Email", key="reg_em")
    pw = st.text_input("Password", type="password", key="reg_pw")
    age = st.number_input("Age", min_value=1, max_value=120, value=21, key="reg_age")
    gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"], index=0, key="reg_gender")
    lang = st.selectbox("Language", ["English","Hindi","Kannada"], key="reg_lang")
    font_size = st.slider("Preferred font size (UI)", min_value=10, max_value=24, value=14, key="reg_font")

    ok, msg = password_is_strong(pw) if pw else (False, "")
    if pw:
        st.markdown(f'<div class="small-muted">{msg}</div>', unsafe_allow_html=True)

    if st.button("Register", use_container_width=True):
        if not fn or not em or not pw:
            st.error("All fields are required.")
        elif not ok:
            st.error(msg)
        else:
            payload = {
                "full_name": fn,
                "email": em,
                "password": pw,
                "age": age,
                "gender": gender if gender != "Prefer not to say" else None,
                "language": lang,
                "font_size": font_size
            }
            res = api("POST", "/register", json=payload)
            if res.status_code in (200, 201):
                st.success("✅ Registration successful! Please log in below.")
                st.session_state.menu_choice = "Login"
                # do not rerun automatically so user can read the message
            else:
                try:
                    st.error(res.json().get("detail", "Registration failed"))
                except Exception:
                    st.error("Registration failed")
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Login":
    #st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="title">Welcome back</div>', unsafe_allow_html=True)

    em = st.text_input("Email", key="login_em")
    pw = st.text_input("Password", type="password", key="login_pw")

    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("Login", use_container_width=True):
            res = api("POST", "/login", json={"email": em, "password": pw})
            if res.status_code == 200:
                st.session_state.token = res.json()["token"]
                st.session_state.flash_message = "Login successful!"
                st.session_state.menu_choice = "Profile"
                st.rerun()
            else:
                st.error(res.json().get("detail", "Login failed"))
    with col2:
        if st.button("Forgot Password?", use_container_width=True):
            st.session_state.menu_choice = "Forgot Password"
            st.session_state.reset_step = 1
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Forgot Password":
    #st.markdown('<div class="card">', unsafe_allow_html=True)
    step = st.session_state.reset_step or 1

    if step == 1:
        st.markdown('<div class="title">Reset password</div>', unsafe_allow_html=True)
        em = st.text_input("Enter your registered email", key="fp_email")
        if st.button("Send OTP", use_container_width=True):
            res = api("POST", "/forgot-password", json={"email": em})
            if res.status_code == 200:
                st.success("OTP sent to your email.")
                st.session_state.reset_step = 2
                st.session_state.reset_email = em
                st.rerun()
            else:
                st.error(res.json().get("detail", "Failed to send OTP"))
    else:
        st.markdown('<div class="title">Reset password</div>', unsafe_allow_html=True)
        otp = st.text_input("Enter OTP", key="fp_otp")
        new_pw = st.text_input("Enter New Password", type="password", key="fp_newpw")
        ok, msg = password_is_strong(new_pw) if new_pw else (False, "")
        if new_pw:
            st.markdown(f'<div class="small-muted">{msg}</div>', unsafe_allow_html=True)
        if st.button("Reset Password", use_container_width=True):
            res = api("POST", "/reset-password",
                      json={"email": st.session_state.reset_email, "otp": otp, "new_password": new_pw})
            if res.status_code == 200:
                st.success("✅ Password reset successful! Please log in.")
                st.session_state.reset_step = None
                st.session_state.menu_choice = "Login"
                st.rerun()
            else:
                st.error(res.json().get("detail", "Reset failed"))
    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Profile":
    #st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="title">Profile Management</div>', unsafe_allow_html=True)

    res = api("GET", "/get-profile")
    if res.status_code != 200:
        st.error("Session expired. Please log in again.")
        st.session_state.token = None
        st.session_state.menu_choice = "Login"
        st.rerun()

    data = res.json()

    # We'll allow editing with Cancel / Save
    edit_mode = st.session_state.get("edit_mode", False)

    col1, col2 = st.columns([3,1])
    with col1:
        if not edit_mode:
            st.subheader(f"{data['full_name']}")
        else:
            new_name = st.text_input("Full Name", value=data["full_name"], key="edit_name")
    with col2:
        # Font size preview adjuster (applies to this UI only via session)
        fs = st.slider("Font size", min_value=10, max_value=24, value=data.get("font_size", 14), key="profile_font")
    st.markdown("---")

    if not edit_mode:
        st.write(f"**Email:** {data['email']}")
        st.write(f"**Age:** {data['age']}")
        st.write(f"**Gender:** {data.get('gender') or 'Not specified'}")
        st.write(f"**Language:** {data['language']}")
        st.write(f"**Font size preference:** {data.get('font_size', 14)}")
        st.markdown("")
        colc, cols = st.columns([1,1])
        with colc:
            if st.button("Edit Profile", use_container_width=True):
                st.session_state.edit_mode = True
                st.rerun()
        with cols:
            if st.button("Logout", use_container_width=True):
                st.session_state.clear()
                for k,v in defaults.items():
                    st.session_state[k] = v
                st.success("Logged out successfully.")
                st.rerun()
    else:
        # Edit form
        new_age = st.number_input("Age", min_value=1, max_value=120, value=data["age"], key="edit_age")
        new_gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"],
                                  index=["Prefer not to say","Male","Female","Other"].index(data.get("gender") or "Prefer not to say"),
                                  key="edit_gender")
        new_lang = st.selectbox("Language", ["English","Hindi","Kannada"],
                                index=["English","Hindi","Kannada"].index(data["language"]),
                                key="edit_lang")
        new_font = st.slider("Font size preference", min_value=10, max_value=24, value=data.get("font_size",14), key="edit_font")

        col_cancel, col_save = st.columns([1,1])
        with col_cancel:
            if st.button("Cancel / Discard", use_container_width=True):
                st.session_state.edit_mode = False
                st.rerun()
        with col_save:
            if st.button("Save Changes", use_container_width=True):
                payload = {
                    "full_name": st.session_state.get("edit_name", data["full_name"]),
                    "age": new_age,
                    "gender": None if new_gender == "Prefer not to say" else new_gender,
                    "language": new_lang,
                    "font_size": new_font
                }
                res2 = api("POST", "/update-profile", json=payload)
                if res2.status_code == 200:
                    st.success("Profile updated successfully.")
                    st.session_state.edit_mode = False
                    st.rerun()
                else:
                    st.error(res2.json().get("detail", "Update failed"))

    st.markdown('</div>', unsafe_allow_html=True)

elif choice == "Logout":
    st.session_state.clear()
    for k, v in defaults.items():
        st.session_state[k] = v
    st.success("Logged out successfully.")
