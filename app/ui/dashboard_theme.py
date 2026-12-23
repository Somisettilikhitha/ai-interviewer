import html
import time
from contextlib import contextmanager
from pathlib import Path

import streamlit as st


ASSISTANT_AVATAR = str(Path(__file__).parent / "assets" / "priya_avatar.svg")

DASHBOARD_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --primary: #2563EB;
  --secondary: #3B82F6;
  --navy: #0F172A;
  --text: #1E293B;
  --muted: #64748B;
  --border: #E2E8F0;
  --subtle: #F8FAFC;
  --blue-bg: #EFF6FF;
  --white: #FFFFFF;
}

html, body, .stApp {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  color: var(--text);
  background: linear-gradient(135deg, #EFF6FF 0%, #F8FAFC 52%, #EEF4FC 100%);
}
header[data-testid="stHeader"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stAppViewContainer"] main .block-container,
[data-testid="stMainBlockContainer"] {
  box-sizing: border-box;
  width: calc(100% - 48px);
  max-width: 920px;
  margin: 36px auto !important;
  padding: 28px 36px 48px !important;
  border: 1px solid #E2E8F0;
  border-radius: 24px;
  background: #FFFFFF;
  box-shadow: 0 24px 70px rgba(30,64,175,.12);
}
h1, h2, h3, p, label { font-family: inherit; }
h1, h2, h3 { color: var(--navy); letter-spacing: -0.025em; }
h1 { font-weight: 800; }
h2, h3 { font-weight: 700; }
p, label, [data-testid="stMarkdownContainer"] { color: var(--text); }

.dashboard-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  min-height: 46px;
  color: var(--navy);
  font-size: 17px;
  font-weight: 800;
}
.dashboard-brand-mark {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 11px;
  background: linear-gradient(145deg, #2563EB, #3B82F6);
  box-shadow: 0 5px 13px rgba(37, 99, 235, .2);
  color: #FFFFFF;
  font-size: 12px;
  letter-spacing: .04em;
}
.dashboard-brand-mark svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.8;
}
.dashboard-account {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  min-height: 44px;
}
.dashboard-account-avatar {
  width: 36px;
  height: 36px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  border: 1px solid #BFDBFE;
  border-radius: 50%;
  background: #EFF6FF;
  color: #1D4ED8;
  font-size: 13px;
  font-weight: 800;
}
.dashboard-account-copy { display: flex; flex-direction: column; min-width: 0; }
.dashboard-account-label {
  color: #64748B;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: .08em;
  text-transform: uppercase;
}
.dashboard-account-value {
  max-width: 250px;
  overflow: hidden;
  color: #1E293B;
  font-size: 13px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.dashboard-heading { margin: 22px 0 20px; }
.dashboard-heading h1 { margin: 0 0 7px; font-size: 32px; }
.dashboard-heading p { margin: 0; color: #64748B; font-size: 14px; line-height: 1.6; }
.dashboard-eyebrow {
  display: inline-flex;
  margin-bottom: 9px;
  color: #1D4ED8;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: .1em;
  text-transform: uppercase;
}
.interview-context-label {
  margin-bottom: 5px;
  color: #1D4ED8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: .06em;
  text-transform: uppercase;
}
.interview-context-value { color: #0F172A; font-size: 14px; font-weight: 700; }
.interview-question {
  margin: 14px 0 8px;
  color: #000000;
  font-size: 15px;
  font-weight: 700;
  line-height: 1.55;
}

[data-testid="stChatMessage"] {
  margin: 10px 0;
  padding: 18px 20px;
  border: 1px solid #E2E8F0;
  border-radius: 15px;
  background: rgba(255,255,255,.94);
  box-shadow: 0 5px 18px rgba(15,23,42,.035);
}
[data-testid="stChatMessage"]:has(.candidate-author) {
  max-width: 92%;
  margin-left: auto;
  border-color: #BFDBFE;
  background: linear-gradient(135deg, #EFF6FF, #FFFFFF);
}
[data-testid="stChatMessage"] img {
  border: 1px solid #DBEAFE;
  border-radius: 50%;
  object-fit: cover;
}
.assistant-author {
  margin-bottom: 5px;
  color: #1D4ED8;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: .02em;
}
.candidate-author {
  margin-bottom: 5px;
  color: #1D4ED8;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: .02em;
}
[data-testid="stButton"] button {
  min-height: 40px;
  border: 1px solid #BFDBFE;
  border-radius: 9px;
  background: #FFFFFF;
  color: #1D4ED8;
  font-weight: 700;
  transition: background 160ms ease, border-color 160ms ease, transform 160ms ease;
}
[data-testid="stButton"] button:hover {
  border-color: #93C5FD;
  background: #EFF6FF;
  color: #1D4ED8;
  transform: translateY(-1px);
}
.st-key-dashboard_logout button {
  border-color: #FCA5A5 !important;
  background: #FEE2E2 !important;
  color: #991B1B !important;
}
.st-key-dashboard_logout button:hover {
  border-color: #F87171 !important;
  background: #FECACA !important;
  color: #7F1D1D !important;
}
[data-testid="stButton"] button[kind="primary"] {
  border-color: #2563EB;
  background: #2563EB;
  color: #FFFFFF;
}
[data-testid="stButton"] button[kind="primary"]:hover {
  border-color: #1D4ED8;
  background: #1D4ED8;
  color: #FFFFFF;
}
[data-testid="stTextInputRootElement"],
[data-testid="stTextArea"] textarea,
[data-testid="stFileUploaderDropzone"] {
  border-color: #CBD5E1;
  border-radius: 10px;
}
[data-testid="stTextArea"] textarea,
[data-testid="stFileUploaderDropzone"] {
  background: #FFFFFF !important;
  color: #1E293B !important;
}
[data-testid="stTextArea"] textarea {
  border: 1px solid #94A3B8 !important;
  border-radius: 8px;
}
[data-testid="stFileUploaderDropzone"] button {
  border-color: #BFDBFE !important;
  background: #FFFFFF !important;
  color: #1D4ED8 !important;
}
[data-testid="stTextInput"] input {
  background: #FFFFFF !important;
  color: #1E293B !important;
}
[data-testid="stTextInput"] input::placeholder {
  color: #64748B !important;
  opacity: 1;
}
[data-testid="stFormSubmitButton"] button {
  border-color: #2563EB !important;
  background: #2563EB !important;
  color: #FFFFFF !important;
}
[data-testid="stFormSubmitButton"] button:hover {
  border-color: #1D4ED8 !important;
  background: #1D4ED8 !important;
  color: #FFFFFF !important;
}
[data-testid="stForm"]:has([data-testid="stTextInputRootElement"]) {
  padding: 9px;
  border: 1px solid #D7E3F3;
  border-radius: 13px;
  background: #F8FBFF;
}
[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stTextArea"] textarea:focus {
  border-color: #60A5FA;
  box-shadow: 0 0 0 3px rgba(59,130,246,.13);
}
[data-testid="stAlert"] { border-radius: 11px; }
[data-testid="stProgress"] [data-baseweb="progress-bar"] > div > div {
  background-color: #BFDBFE !important;
  border-radius: 999px;
}
[data-testid="stProgress"] [data-baseweb="progress-bar"] > div > div > div {
  background-color: #1D4ED8 !important;
  border-radius: 999px;
}
[data-testid="stExpander"] {
  border: 1px solid #E2E8F0;
  border-radius: 11px;
  background: #FFFFFF;
}
@media (max-width: 700px) {
  [data-testid="stAppViewContainer"] main .block-container,
  [data-testid="stMainBlockContainer"] {
    width: calc(100% - 24px);
    margin: 12px auto !important;
    padding: 20px 16px 36px !important;
    border-radius: 16px;
  }
  .dashboard-account-value { max-width: 140px; }
  .dashboard-heading h1 { font-size: 27px; }
}
</style>
"""


def apply_dashboard_theme():
    st.markdown(DASHBOARD_CSS, unsafe_allow_html=True)


@contextmanager
def candidate_message(name):
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(
            f'<div class="candidate-author">{html.escape(name)}</div>',
            unsafe_allow_html=True,
        )
        yield


@contextmanager
def assistant_message(message_id):
    seen_messages = st.session_state.setdefault("assistant_seen_messages", set())
    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        if message_id not in seen_messages:
            with st.spinner("Chaitra AI is typing..."):
                time.sleep(1.35)
            seen_messages.add(message_id)
        st.markdown(
            '<div class="assistant-author">Chaitra AI</div>',
            unsafe_allow_html=True,
        )
        yield
