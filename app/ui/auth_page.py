import streamlit as st


AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { --blue:#2563EB; --navy:#0F172A; --text:#1E293B; --muted:#64748B; --line:#E2E8F0; }
.stApp { background:#F8FAFC; font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1000px; padding-top:16px; padding-bottom:20px; }
.auth-brand, .auth-brand:hover, .auth-brand:focus, .auth-brand:visited { display:flex; align-items:center; gap:10px; color:var(--navy) !important; font-size:17px; font-weight:800; text-decoration:none !important; margin-bottom:16px; }
.auth-mark { width:38px; height:38px; display:grid; place-items:center; border-radius:11px; background:var(--blue); color:white; }
.auth-mark svg { width:20px; height:20px; fill:none; stroke:currentColor; stroke-linecap:round; stroke-linejoin:round; stroke-width:1.8; }
.stHorizontalBlock { gap:0 !important; border:1px solid #CBD5E1; border-radius:18px; overflow:hidden; background:white; box-shadow:0 20px 55px rgba(15,23,42,.08); }
.stHorizontalBlock [data-testid="column"] { padding:0; }
.stHorizontalBlock > div:first-child { background:linear-gradient(145deg,#1D4ED8,#2563EB 62%,#3B82F6); }
.stHorizontalBlock > div:nth-child(2) { padding:30px 40px !important; box-sizing:border-box; }
.auth-aside { min-height:440px; height:100%; box-sizing:border-box; display:flex; flex-direction:column; justify-content:space-between; padding:38px; color:white; background:linear-gradient(145deg,#1D4ED8,#2563EB 62%,#3B82F6); }
.auth-aside h1 { margin:0 0 16px; font-size:38px; line-height:1.13; letter-spacing:-.04em; }
.auth-aside p { color:#DBEAFE; line-height:1.75; }
.auth-aside-note { border-top:1px solid rgba(255,255,255,.25); padding-top:18px; color:#DBEAFE; font-size:12px; line-height:1.6; }
.stHorizontalBlock > div:nth-child(2) h2 { margin:0 0 8px; color:var(--navy); font-size:29px; letter-spacing:-.03em; }
.auth-subtitle { margin:0 0 24px; color:var(--muted); font-size:14px; line-height:1.6; }
.auth-switch { margin-top:16px; text-align:center; color:var(--muted); font-size:13px; }
.auth-switch a { color:var(--blue); font-weight:700; text-decoration:none; }
.auth-demo-separator { display:flex; align-items:center; gap:10px; margin:18px 0; color:#94A3B8; font-size:11px; }
.auth-demo-separator:before,.auth-demo-separator:after { content:""; height:1px; flex:1; background:var(--line); }
[data-testid="stForm"] { border:0; padding:0; }
[data-testid="stFormSubmitButton"] button,[data-testid="stButton"] button { width:100%; min-height:44px; border-radius:9px; font-weight:700; }
[data-testid="stFormSubmitButton"] button { width:100%; background:var(--blue); border:1px solid var(--blue); color:white; }
[data-testid="stFormSubmitButton"] button:hover { background:#1D4ED8; border-color:#1D4ED8; color:white; }
[data-testid="stButton"] button { background:white; border:1px solid #BFDBFE; color:#1D4ED8; }
.auth-back { display:flex; justify-content:space-between; margin-bottom:18px; font-size:13px; }
.auth-back a { color:var(--muted); text-decoration:none; font-weight:600; }
@media(max-width:760px) {
  .block-container { padding:12px; }
  .stHorizontalBlock { gap:0 !important; flex-wrap:wrap; }
  .stHorizontalBlock [data-testid="column"] { width:100% !important; }
  .stHorizontalBlock > div:nth-child(2) { padding:30px 24px !important; }
  .auth-aside { min-height:230px; padding:28px; }
  .auth-aside h1 { font-size:29px; }
  .auth-aside-note { margin-top:24px; }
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
        '<a class="auth-brand" href="?view=landing"><span class="auth-mark">'
        '<svg viewBox="0 0 24 24" role="img" aria-label="Chat">'
        '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>'
        '</svg></span>'
        '<span>AI Interviewer</span></a>',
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
