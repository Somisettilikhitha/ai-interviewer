import streamlit as st

from app.ui.landing_page import icon


AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { --blue:#2563EB; --navy:#0F172A; --text:#1E293B; --muted:#64748B; --line:#E2E8F0; }
.stApp { background:#F8FAFC; font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; }
header[data-testid="stHeader"] { background:transparent; }
.block-container,
[data-testid="stAppViewContainer"] main .block-container,
[data-testid="stMainBlockContainer"] { width:calc(100% - 32px) !important; max-width:940px !important; margin:12px auto !important; padding-top:12px !important; padding-bottom:16px !important; }
.auth-brand, .auth-brand:hover, .auth-brand:focus, .auth-brand:visited { display:flex; align-items:center; gap:10px; color:var(--navy) !important; font-size:17px; font-weight:800; text-decoration:none !important; margin-bottom:12px; }
.auth-mark { width:38px; height:38px; display:grid; place-items:center; border-radius:11px; background:var(--blue); color:white; }
.auth-mark svg { width:20px; height:20px; fill:none; stroke:currentColor; stroke-linecap:round; stroke-linejoin:round; stroke-width:1.8; }
.stHorizontalBlock { gap:0 !important; border:1px solid #CBD5E1; border-radius:18px; overflow:hidden; background:white; box-shadow:0 20px 55px rgba(15,23,42,.08); }
.stHorizontalBlock [data-testid="column"] { padding:0; }
.stHorizontalBlock > div:first-child { position:relative; background:linear-gradient(145deg,#1D4ED8,#2563EB 62%,#3B82F6); }
.stHorizontalBlock > [data-testid="stColumn"]:first-child { display:flex; flex-direction:column; }
.stHorizontalBlock > [data-testid="stColumn"]:first-child > [data-testid="stVerticalBlockBorderWrapper"] { display:flex; flex:1; }
.stHorizontalBlock > [data-testid="stColumn"]:first-child > [data-testid="stVerticalBlockBorderWrapper"] > div,
.stHorizontalBlock > [data-testid="stColumn"]:first-child [data-testid="stVerticalBlock"],
.stHorizontalBlock > [data-testid="stColumn"]:first-child [data-testid="stElementContainer"],
.stHorizontalBlock > [data-testid="stColumn"]:first-child [data-testid="stMarkdown"],
.stHorizontalBlock > [data-testid="stColumn"]:first-child [data-testid="stMarkdownContainer"] { display:flex; flex:1; flex-direction:column; }
.stHorizontalBlock > div:nth-child(2) { padding:20px 28px !important; box-sizing:border-box; }
.stHorizontalBlock > div:nth-child(2) [data-testid="stVerticalBlock"] { gap:.6rem !important; }
.auth-aside { position:relative; flex:1; min-height:320px; width:100%; box-sizing:border-box; display:flex; flex-direction:column; justify-content:space-between; padding:26px; color:white; background:linear-gradient(145deg,#1D4ED8,#2563EB 62%,#3B82F6); }
.auth-aside h1 { margin:0 0 12px; font-size:34px; line-height:1.13; letter-spacing:-.04em; }
.auth-aside p { color:#DBEAFE; line-height:1.6; }
.auth-aside-note { position:absolute; left:26px; right:26px; bottom:42px; border-top:1px solid rgba(255,255,255,.25); padding-top:14px; color:#DBEAFE; font-size:12px; line-height:1.5; }
.stHorizontalBlock > div:nth-child(2) h2 { margin:0 0 6px; color:var(--navy); font-size:26px; letter-spacing:-.03em; }
.auth-subtitle { margin:0 0 10px; color:var(--muted); font-size:13px; line-height:1.5; }
.auth-switch { margin-top:6px; text-align:center; color:var(--muted); font-size:12px; }
.auth-switch a { color:var(--blue); font-weight:700; text-decoration:none; }
.auth-demo-separator { display:flex; align-items:center; gap:10px; margin:8px 0; color:#94A3B8; font-size:11px; }
.auth-demo-separator:before,.auth-demo-separator:after { content:""; height:1px; flex:1; background:var(--line); }
[data-testid="stForm"] { border:0; padding:0; }
[data-testid="stTextInputRootElement"] { border:1px solid #94A3B8 !important; border-radius:8px; background:#FFFFFF !important; }
[data-testid="stTextInputRootElement"] input { background:transparent !important; color:var(--text) !important; }
[data-testid="stTextInputRootElement"]:focus-within { border-color:var(--blue) !important; box-shadow:0 0 0 3px rgba(37,99,235,.14); }
[data-testid="stFormSubmitButton"] button,[data-testid="stButton"] button { width:100%; min-height:40px; border-radius:9px; font-weight:700; }
[data-testid="stFormSubmitButton"] button { width:100%; background:var(--blue); border:1px solid var(--blue); color:white; }
[data-testid="stFormSubmitButton"] button:hover { background:#1D4ED8; border-color:#1D4ED8; color:white; }
[data-testid="stButton"] button { background:white; border:1px solid #BFDBFE; color:#1D4ED8; }
.auth-back { display:flex; justify-content:space-between; margin-bottom:8px; font-size:12px; }
.auth-back a { color:var(--muted); text-decoration:none; font-weight:600; }
@media(max-width:760px) {
  .block-container,
  [data-testid="stAppViewContainer"] main .block-container,
  [data-testid="stMainBlockContainer"] { width:calc(100% - 24px) !important; padding:12px !important; }
  .stHorizontalBlock { gap:0 !important; flex-wrap:wrap; }
  .stHorizontalBlock [data-testid="column"] { width:100% !important; }
  .stHorizontalBlock > div:nth-child(2) { padding:20px 22px !important; }
  .auth-aside { min-height:200px; height:auto; padding:22px; }
  .auth-aside h1 { font-size:29px; }
  .auth-aside-note { position:static; margin-top:16px; }
}
</style>
"""


def render_auth_page(mode: str) -> dict | None:
    is_signup = mode == "signup"
    st.markdown(AUTH_CSS, unsafe_allow_html=True)
    title = "Create your account" if is_signup else "Welcome back"
    headline = "Practice with purpose." if is_signup else "Your next great interview starts here."
    intro = (
        "Create an account to access your interview dashboard and start practicing."
        if is_signup
        else "Sign in to continue to your interview dashboard and practice."
    )
    st.markdown(
        f'<a class="auth-brand" href="?view=landing"><span class="auth-mark">'
        f'{icon("bot", 20)}</span><span>AI Interviewer</span></a>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="small")
    with left:
        st.markdown(
            f'<div class="auth-aside"><div><h1>{headline}</h1><p>{intro}</p></div>'
            '<div class="auth-aside-note">A focused space to practice role-specific interviews, '
            'review feedback, and build confidence at your own pace.</div></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            f'<div><div class="auth-back">'
            f'<a href="?view=landing">← Back to home</a>'
            f'<a href="?view={"login" if is_signup else "signup"}">'
            f'{"Sign in" if is_signup else "Create account"}</a></div>'
            f'<h2>{title}</h2><p class="auth-subtitle">'
            f'{"It takes a minute to get started." if is_signup else "Enter your account details to continue."}'
            '</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("create_account_form" if is_signup else "login_form"):
            if is_signup:
                name = st.text_input("Full name", max_chars=100)
            else:
                name = ""
            email = st.text_input("Email address", max_chars=254)
            password = st.text_input(
                "Password",
                type="password",
                max_chars=128,
                help="Use at least 8 characters." if is_signup else None,
            )
            confirm_password = (
                st.text_input("Confirm password", type="password", max_chars=128)
                if is_signup
                else ""
            )
            submitted = st.form_submit_button(
                "Create account" if is_signup else "Sign in",
                type="primary",
            )
        if submitted and is_signup and password != confirm_password:
            st.error("Passwords do not match.")
            submitted = False
        result = (
            {
                "action": "signup",
                "name": name,
                "email": email,
                "password": password,
                "confirm_password": confirm_password,
            }
            if submitted and is_signup
            else {"action": "login", "email": email, "password": password}
            if submitted
            else None
        )
        st.markdown('<div class="auth-demo-separator">OR</div>', unsafe_allow_html=True)
        if st.button("Try Demo — continue without an account", key=f"{mode}_try_demo"):
            result = {"action": "demo"}
        st.markdown(
            f'<p class="auth-switch">{"Already have an account?" if is_signup else "New to AI Interviewer?"} '
            f'<a href="?view={"login" if is_signup else "signup"}">'
            f'{"Sign in" if is_signup else "Create an account"}</a></p>',
            unsafe_allow_html=True,
        )
    return result
