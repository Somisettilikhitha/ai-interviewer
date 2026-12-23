import html
import os
import re
import sys
from pathlib import Path

import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="AI Interviewer", page_icon="AI", layout="wide")

_PROJECT_ROOT = str(Path(__file__).resolve().parents[2])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from app.core.config import settings
from app.integrations.avatar_provider import AvatarProviderUnavailable, managed_agent_embed_url
from app.ui.auth_page import render_auth_page
from app.ui.dashboard_theme import (
    apply_dashboard_theme,
    assistant_message,
    candidate_message,
)
from app.ui.landing_page import render_landing_page

API_URL = os.getenv("API_URL")
if not API_URL and any(
    Path(secret_path).exists() for secret_path in st.config.get_option("secrets.files")
):
    try:
        API_URL = st.secrets["API_URL"]
    except KeyError:
        pass
if not API_URL:
    API_URL = "http://127.0.0.1:8000/api/v1"
API_URL = str(API_URL).rstrip("/")

def auth_headers():
    token = st.session_state.get("auth_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_get(path):
    response = requests.get(API_URL + path, headers=auth_headers(), timeout=15)
    response.raise_for_status()
    return response.json()


def api_post(path, json=None, files=None):
    response = requests.post(
        API_URL + path,
        json=json,
        files=files,
        headers=auth_headers(),
        timeout=30,
    )
    if not response.ok:
        try:
            detail = response.json()["detail"]
            message = detail["message"] if isinstance(detail, dict) else detail
            raise RuntimeError(message)
        except (KeyError, ValueError, TypeError):
            raise RuntimeError("The request could not be completed.") from None
    return response.json()


def api_patch(path, json=None):
    response = requests.patch(
        API_URL + path,
        json=json,
        headers=auth_headers(),
        timeout=30,
    )
    if not response.ok:
        try:
            detail = response.json()["detail"]
            message = detail["message"] if isinstance(detail, dict) else detail
            raise RuntimeError(message)
        except (KeyError, ValueError, TypeError):
            raise RuntimeError("The request could not be completed.") from None
    return response.json()


def reset_interview_state():
    for key in (
        "interview_id",
        "candidate_name",
        "candidate_name_reply",
        "resume_uploaded",
        "resume_summary",
        "resume_filename",
        "confirmed_target_role",
        "role_confirmed_for",
        "experience_level",
        "experience_response",
        "experience_confirmed_for",
        "interview_mode",
        "interview_mode_response",
        "mode_confirmed_for",
        "assistant_seen_messages",
        "report",
        "interview_notice",
    ):
        st.session_state.pop(key, None)
    st.session_state.interview_id = None
    st.session_state.resume_uploaded = False


def auth_error_message(response):
    try:
        detail = response.json().get("detail", "Authentication request failed.")
    except ValueError:
        return "Authentication request failed."
    if isinstance(detail, list):
        return detail[0].get("msg", "Please check the information you entered.")
    return detail if isinstance(detail, str) else "Authentication request failed."


def accept_auth_session(session):
    previous_token = st.session_state.get("auth_token")
    if previous_token:
        try:
            requests.delete(
                API_URL + "/auth/session",
                headers={"Authorization": f"Bearer {previous_token}"},
                timeout=15,
            ).raise_for_status()
        except requests.RequestException:
            st.warning("The previous session could not be revoked.")
    reset_interview_state()
    st.session_state.auth_token = session["access_token"]
    st.session_state.auth_user = session.get("user")
    st.session_state.is_demo = session.get("is_demo", False)
    st.query_params["view"] = "dashboard"
    st.rerun()


def run_auth_action(action):
    if action["action"] == "demo":
        endpoint = "/auth/demo"
        payload = {}
    else:
        endpoint = "/auth/signup" if action["action"] == "signup" else "/auth/login"
        payload = {
            key: action[key]
            for key in ("name", "email", "password", "confirm_password")
            if key in action
        }
    try:
        response = requests.post(API_URL + endpoint, json=payload, timeout=20)
    except requests.RequestException:
        st.error("Could not reach the API. Make sure the FastAPI service is running.")
        return
    if not response.ok:
        st.error(auth_error_message(response))
        return
    accept_auth_session(response.json())


view = st.query_params.get("view", "landing")

if view == "landing":
    render_landing_page()
    st.stop()

if view in ("login", "signup"):
    action = render_auth_page(view)
    if action:
        run_auth_action(action)
    st.stop()

if view == "demo":
    run_auth_action({"action": "demo"})
    st.stop()

if view != "dashboard":
    st.query_params["view"] = "landing"
    st.rerun()

auth_token = st.session_state.get("auth_token")
if not auth_token:
    st.query_params["view"] = "login"
    st.rerun()

try:
    session_response = requests.get(
        API_URL + "/auth/me",
        headers=auth_headers(),
        timeout=15,
    )
except requests.RequestException:
    st.error("Could not reach the API. Make sure the FastAPI service is running.")
    st.stop()
if not session_response.ok:
    st.session_state.pop("auth_token", None)
    st.session_state.pop("auth_user", None)
    st.session_state.pop("is_demo", None)
    reset_interview_state()
    st.query_params["view"] = "login"
    st.rerun()
session_data = session_response.json()
st.session_state.is_demo = session_data["is_demo"]
st.session_state.auth_user = session_data["user"]

apply_dashboard_theme()
brand_column, account_column, logout_column = st.columns([5, 3, 1])
with brand_column:
    st.markdown(
        '<div class="dashboard-brand"><span class="dashboard-brand-mark">'
        '<svg viewBox="0 0 24 24" role="img" aria-label="Chat">'
        '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>'
        "</svg></span>"
        "<span>AI Interviewer</span></div>",
        unsafe_allow_html=True,
    )
with account_column:
    if st.session_state.is_demo:
        account_label = "DEMO ACCESS"
        account_value = "Practice account"
        account_initial = "D"
    else:
        account_email = str(st.session_state.auth_user.get("email") or "Account")
        account_label = "SIGNED IN"
        account_value = account_email
        account_initial = account_email[:1].upper()
    st.markdown(
        '<div class="dashboard-account">'
        f'<span class="dashboard-account-avatar">{html.escape(account_initial)}</span>'
        '<span class="dashboard-account-copy">'
        f'<span class="dashboard-account-label">{html.escape(account_label)}</span>'
        f'<span class="dashboard-account-value">{html.escape(account_value)}</span>'
        "</span></div>",
        unsafe_allow_html=True,
    )
with logout_column:
    logout_clicked = st.button("Log out", key="dashboard_logout")

if logout_clicked:
    try:
        requests.delete(
            API_URL + "/auth/session",
            headers=auth_headers(),
            timeout=15,
        ).raise_for_status()
    except requests.RequestException:
        st.error("Could not end the session. Please try logging out again.")
        st.stop()
    for key in ("auth_token", "auth_user", "is_demo"):
        st.session_state.pop(key, None)
    reset_interview_state()
    st.query_params["view"] = "landing"
    st.rerun()

st.markdown(
    '<div class="dashboard-heading">'
    '<span class="dashboard-eyebrow">PERSONALIZED INTERVIEW PRACTICE</span>'
    "<h1>Practice with confidence.</h1>"
    "<p>Prepare for your next opportunity with a focused, resume-aware practice session.</p>"
    "</div>",
    unsafe_allow_html=True,
)
interview_notice = st.session_state.pop("interview_notice", None)
if interview_notice:
    st.warning(interview_notice)
if st.session_state.is_demo:
    st.info("Demo session — Your practice activity is kept separate from registered accounts.")

if "interview_id" not in st.session_state:
    st.session_state.interview_id = None
if "resume_uploaded" not in st.session_state:
    st.session_state.resume_uploaded = False


def render_resume_summary(summary):
    st.caption("Automatically extracted from your resume. Please review it for accuracy.")
    sections = (
        ("skills", "Skills"),
        ("education", "Education"),
        ("experience", "Experience"),
        ("projects", "Projects"),
        ("certifications", "Certifications"),
    )
    for key, title in sections:
        st.markdown(f"**{title}**")
        items = summary.get(key, [])
        if not items:
            st.caption("No entries detected.")
        elif key == "skills":
            st.write(", ".join(items))
        else:
            for item in items:
                st.markdown(f"- {item.lstrip('•*- ').strip()}")


def suggest_target_role(summary):
    skills = {str(skill).lower() for skill in summary.get("skills", [])}
    resume_text = " ".join(
        str(item).lower()
        for section in ("experience", "projects", "summary")
        for item in summary.get(section, [])
    )
    if "data scientist" in resume_text:
        return "Data Scientist"
    if "data analyst" in resume_text:
        return "Data Analyst"
    if "machine learning" in resume_text or skills.intersection(
        {"tensorflow", "pytorch"}
    ):
        return "AI / Machine Learning Engineer"
    if skills.intersection({"react", "javascript", "typescript"}):
        return "Frontend Developer"
    if skills.intersection({"aws", "docker", "kubernetes"}):
        return "Cloud / DevOps Engineer"
    if skills.intersection({"python", "fastapi", "django"}):
        return "Python Developer"
    if "java" in skills:
        return "Java Developer"
    if skills.intersection({"sql", "postgresql", "mongodb"}):
        return "Backend Developer"
    return "Software Engineer"


def normalize_experience_level(response):
    answer = response.strip().lower()
    if (
        re.search(r"\bfresher\b|\bbeginner\b|\bno experience\b", answer)
        or answer == "0"
    ):
        return "Fresher"
    if re.search(r"\b5\s*\+", answer) or "more than 5" in answer or "over 5" in answer:
        return "5+ years"

    match = re.search(r"\d+(?:\.\d+)?", answer)
    if not match:
        return None
    years = float(match.group())
    if years <= 0:
        return "Fresher"
    if years <= 2:
        return "0-2 years"
    if years <= 5:
        return "3-5 years"
    return "5+ years"


def normalize_interview_mode(response):
    answer = response.strip().lower()
    has_text = re.search(r"\btext\b", answer) is not None
    has_video = re.search(r"\bvideo\b", answer) is not None
    if has_text == has_video:
        return None
    return "text" if has_text else "video"


def upload_resume(interview_id, uploaded):
    return api_post(
        f"/interviews/{interview_id}/resume",
        files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
    )


def render_chat_composer(placeholder, key):
    composer = st.empty()
    with composer.container():
        with st.form(f"chat_composer_{key}"):
            input_column, send_column = st.columns([10, 1])
            with input_column:
                message = st.text_input(
                    "Your message",
                    placeholder=placeholder,
                    key=key,
                    label_visibility="collapsed",
                )
            with send_column:
                submitted = st.form_submit_button("Send", type="primary")
    if not submitted:
        return None, composer
    if not message.strip():
        st.error("Type a message before sending.")
        return None, composer
    return message.strip(), composer


def render_interview_setup(interview=None):
    if interview is None:
        candidate_name = st.session_state.get("candidate_name")
        if not candidate_name:
            with assistant_message("ask-name"):
                st.markdown(
                    "Hi! I’m Chaitra AI, your interview coach. Let’s start with your name. "
                    "What should I call you?"
                )
            name, composer = render_chat_composer(
                "Type your name",
                "candidate_name_reply",
            )
            if not name:
                return
            composer.empty()
            candidate_name = name
            st.session_state.candidate_name = candidate_name
        with candidate_message(candidate_name):
            st.write(candidate_name)
        with assistant_message("request-resume"):
            st.markdown(
                f"Thanks, {candidate_name}! I’m Chaitra AI, and I’ll guide you through "
                "your interview practice. Next, upload your PDF resume. "
                "I’ll review its extracted details, suggest a role for you to "
                "confirm or edit, then ask which interview mode you prefer."
            )
        with st.form("resume_first_form"):
            uploaded = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
            resume_consent = st.checkbox(
                "I consent to my uploaded resume being parsed for interview preparation."
            )
            submitted = st.form_submit_button("Upload resume", type="primary")
        if not submitted:
            return
        if uploaded is None:
            st.error("Upload a PDF resume to continue.")
            return
        if not resume_consent:
            st.error("Consent is required before processing your resume.")
            return
        try:
            created = api_post(
                "/interviews",
                json={
                    "name": candidate_name,
                    "target_role": "Role to be confirmed after resume review",
                    "experience_level": "Fresher",
                    "mode": "text",
                },
            )
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            st.error(str(exc))
            return
        st.session_state.interview_id = created["id"]
        try:
            result = upload_resume(created["id"], uploaded)
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            st.error(str(exc))
            return
        st.session_state.resume_uploaded = True
        st.session_state.resume_summary = result
        st.session_state.resume_filename = uploaded.name
        st.rerun()

    interview_id = interview["id"]
    if not st.session_state.get("resume_uploaded"):
        with candidate_message(interview["candidate_name"]):
            st.write(interview["candidate_name"])
        with assistant_message("request-resume"):
            st.markdown(
                f"Thanks, {interview['candidate_name']}! I’m Chaitra AI, your interview "
                "coach. Please upload your PDF resume so I can review it before "
                "recommending a role."
            )
        with st.form(f"resume_retry_form_{interview_id}"):
            uploaded = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
            resume_consent = st.checkbox(
                "I consent to my uploaded resume being parsed for interview preparation."
            )
            submitted = st.form_submit_button("Process resume", type="primary")
        if submitted:
            if uploaded is None:
                st.error("Upload a PDF resume to continue.")
            elif not resume_consent:
                st.error("Consent is required before processing your resume.")
            else:
                try:
                    result = upload_resume(interview_id, uploaded)
                except (requests.RequestException, RuntimeError, ValueError) as exc:
                    st.error(str(exc))
                else:
                    st.session_state.resume_uploaded = True
                    st.session_state.resume_summary = result
                    st.session_state.resume_filename = uploaded.name
                    st.rerun()
        return

    result = st.session_state.resume_summary
    summary = result["summary"]
    suggestion = suggest_target_role(summary)
    detected_skills = summary.get("skills", [])
    with candidate_message(interview["candidate_name"]):
        st.write(interview["candidate_name"])
    with assistant_message("request-resume"):
        st.markdown(
            f"Thanks, {interview['candidate_name']}! I’m Chaitra AI, your interview "
            "coach. Please upload your PDF resume so I can review it before "
            "recommending a role."
        )
    with candidate_message(interview["candidate_name"]):
        st.write(f"I uploaded my resume: {st.session_state.get('resume_filename', 'PDF resume')}")
    with assistant_message(f"resume-review-{interview_id}"):
        st.markdown(
            f"Thanks, {interview['candidate_name']}. I’ve reviewed the resume. "
            f"The extracted skills include **{', '.join(detected_skills) if detected_skills else 'no recognized skills'}**. "
            f"A possible target role is **{suggestion}**. This is only a suggestion; "
            "please confirm it or enter the role you want to practice for."
        )
        with st.expander("Review extracted resume summary"):
            render_resume_summary(summary)

    if st.session_state.get("role_confirmed_for") != interview_id:
        role_controls = st.empty()
        with role_controls.container():
            target_role = st.text_input(
                "Confirm or edit your target role",
                value=suggestion,
                key=f"target_role_{interview_id}",
            )
            confirm_role = st.button(
                "Confirm target role",
                type="primary",
                key=f"confirm_role_{interview_id}",
            )
        if not confirm_role:
            return
        if not target_role.strip():
            st.error("Enter a target role to continue.")
            return
        role_controls.empty()
        st.session_state.confirmed_target_role = target_role.strip()
        st.session_state.role_confirmed_for = interview_id

    target_role = st.session_state.confirmed_target_role
    with candidate_message(interview["candidate_name"]):
        st.write(f"I want to practice for **{target_role}**.")
    with assistant_message(f"ask-experience-{interview_id}"):
        st.markdown(
            "Thanks. How many years of work experience do you have? You can enter "
            "“Fresher” or a number, such as “2 years”."
        )
    if st.session_state.get("experience_confirmed_for") != interview_id:
        experience_response, composer = render_chat_composer(
            "Type Fresher or your years of experience",
            f"experience_input_{interview_id}",
        )
        if not experience_response:
            return
        experience_level = normalize_experience_level(experience_response)
        if experience_level is None:
            st.error("Please enter “Fresher” or a number of years, such as “2 years”.")
            return
        composer.empty()
        st.session_state.experience_level = experience_level
        st.session_state.experience_response = experience_response
        st.session_state.experience_confirmed_for = interview_id

    experience = st.session_state.experience_level
    with candidate_message(interview["candidate_name"]):
        st.write(st.session_state.experience_response)
    with assistant_message(f"ask-mode-{interview_id}"):
        st.markdown(
            f"Got it — I’ll tailor the interview for **{experience}**. How would "
            "you like to take the interview? Type **Text** or **Video**."
        )
    if st.session_state.get("mode_confirmed_for") != interview_id:
        mode_response, composer = render_chat_composer(
            "Type Text or Video",
            f"mode_input_{interview_id}",
        )
        if not mode_response:
            return
        interview_mode = normalize_interview_mode(mode_response)
        if interview_mode is None:
            st.error("Please reply with either “Text” or “Video”.")
            return
        composer.empty()
        st.session_state.interview_mode = interview_mode
        st.session_state.interview_mode_response = mode_response
        st.session_state.mode_confirmed_for = interview_id

    chosen_mode = st.session_state.interview_mode
    video_mode = chosen_mode == "video"
    with candidate_message(interview["candidate_name"]):
        st.write(st.session_state.interview_mode_response)
    with assistant_message(f"confirm-mode-{interview_id}"):
        if video_mode:
            st.markdown(
                "Great, we’ll use video. It opens the configured Beyond Presence "
                "agent separately; it does not receive your resume or add its "
                "transcript to the local scorecard."
            )
        else:
            st.markdown(
                "Great, we’ll use text. Your resume will help prepare the interview "
                "questions, and your answers will be sent to the configured AI provider."
            )
    if video_mode:
        consent = st.checkbox(
            "I consent to Beyond Presence processing my camera and microphone streams for this video session.",
            key=f"consent_video_{interview_id}",
        )
    else:
        consent = st.checkbox(
            "I consent to my resume and answers being sent to the configured AI provider.",
            key=f"consent_text_{interview_id}",
        )

    if st.button(
        "Start video interview" if video_mode else "Start text interview",
        type="primary",
        key=f"start_interview_{interview_id}",
    ):
        if not consent:
            st.error("Consent is required before starting the interview.")
            return
        try:
            api_patch(
                f"/interviews/{interview_id}/setup",
                json={
                    "target_role": target_role,
                    "experience_level": experience,
                    "mode": chosen_mode,
                },
            )
            if chosen_mode == "text":
                api_post(f"/interviews/{interview_id}/start")
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            st.error(str(exc))
            return
        with candidate_message(interview["candidate_name"]):
            st.write(f"I’d like a {'video' if video_mode else 'text'} interview for **{target_role}**.")
        with assistant_message(f"interview-started-{interview_id}"):
            st.markdown(
                "I’ve prepared your interview. " +
                ("Opening the configured video interviewer now." if video_mode else "Let’s begin with your first question.")
            )
        st.rerun()


if st.session_state.interview_id is None:
    render_interview_setup()
else:
    interview_id = st.session_state.interview_id
    try:
        interview = api_get(f"/interviews/{interview_id}")
    except requests.HTTPError as exc:
        if exc.response is None or exc.response.status_code != 404:
            raise
        reset_interview_state()
        st.session_state.interview_notice = (
            "That interview is unavailable in this session. Start a new interview to continue."
        )
        st.rerun()
    status_label = (
        "Video session"
        if interview["mode"] == "video"
        else interview["status"].replace("_", " ").capitalize()
    )
    with st.container(border=True):
        candidate_column, role_column, status_column = st.columns(3)
        with candidate_column:
            st.markdown('<div class="interview-context-label">Candidate</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="interview-context-value">{html.escape(interview["candidate_name"])}</div>',
                unsafe_allow_html=True,
            )
        with role_column:
            st.markdown('<div class="interview-context-label">Target role</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="interview-context-value">{html.escape(interview["target_role"])}</div>',
                unsafe_allow_html=True,
            )
        with status_column:
            st.markdown('<div class="interview-context-label">Session status</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="interview-context-value">{html.escape(status_label)}</div>',
                unsafe_allow_html=True,
            )

    if interview["mode"] == "video":
        st.subheader("Video interview")
        st.info(
            "This session is hosted by your Beyond Presence Managed Agent and follows the prompt "
            "configured in Bey Studio. This prototype does not send the app's resume or generated "
            "questions to the agent, and it does not import the provider transcript into the local report. "
            "The agent must ask for the target role itself; transcripts are available in Bey Studio."
        )
        try:
            embed_url = managed_agent_embed_url(settings.beyond_presence_agent_id)
        except AvatarProviderUnavailable as exc:
            st.error(str(exc))
        else:
            components.iframe(embed_url, height=700, scrolling=True)
            st.link_button("Open interview in a new tab", embed_url)
        if st.button("Start a new interview"):
            reset_interview_state()
            st.rerun()

    elif interview["status"] == "setup":
        render_interview_setup(interview)

    elif interview["status"] == "in_progress":
        st.subheader("Interview room")
        result = api_get(f"/interviews/{interview_id}")
        questions = result["questions"]
        total_question_count = len(questions)
        answered_count = sum(
            bool(
                str(
                    st.session_state.get(
                        f"answer_{question['id']}",
                        question["answer_text"] or "",
                    )
                    or ""
                ).strip()
            )
            for question in questions
        )
        st.progress(answered_count / max(total_question_count, 1))
        st.write(f"Answers filled: {answered_count} / {total_question_count}")
        st.subheader("All interview questions")
        answers = []
        for question in questions:
            st.markdown(
                f'<div class="interview-question"><strong>{question["sequence_number"]}. '
                f'</strong>{html.escape(str(question["question_text"]))}</div>',
                unsafe_allow_html=True,
            )
            answer = st.text_area(
                f"Your answer to question {question['sequence_number']}",
                value=question["answer_text"] or "",
                height=180,
                key=f"answer_{question['id']}",
            )
            answers.append({"question_id": question["id"], "answer": answer})
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit answers", type="primary"):
                try:
                    outcome = api_post(
                        f"/interviews/{interview_id}/answers",
                        {"answers": answers},
                    )
                    if outcome["complete"]:
                        api_post(f"/interviews/{interview_id}/complete")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        with col2:
            if st.button("End interview"):
                report = api_post(f"/interviews/{interview_id}/complete")
                st.session_state.report = report
                st.rerun()

    elif interview["status"] == "completed":
        st.subheader("Interview results")
        report = api_get(f"/interviews/{interview_id}/report")
        st.metric("Overall practice score", f"{report['overall_score']}/100")
        st.info(f"Practice outcome: **{report['outcome_band']}**")
        st.warning(report["disclaimer"])
        for name, item in report["category_scores"].items():
            st.write(f"**{name}: {item['score']}**")
            st.caption(item["rationale"])
        st.subheader("Strengths")
        for item in report["strengths"]:
            st.write("- " + item)
        st.subheader("Improvement areas")
        for item in report["improvement_areas"]:
            st.write("- " + item)
        st.subheader("Question feedback")
        for item in report["question_feedback"]:
            with st.expander(item["question"]):
                st.write(f"Your answer: {item['answer']}")
                st.write(item["feedback"])
        if st.button("Start a new interview"):
            reset_interview_state()
            st.rerun()
