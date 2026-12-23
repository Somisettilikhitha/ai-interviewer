# AI Interviewer

A resume-aware interview practice app built with Streamlit and FastAPI. Practice role-specific interviews and review feedback to help prepare for your next opportunity.

**[Launch the live app](https://likhitha-ai-interviewer.streamlit.app/)**

## Features

- Create an account or try the app in demo mode.
- Upload a PDF resume and review a suggested target role.
- Practice text interviews with questions tailored to your role and resume.
- Review interview answers and a scorecard with feedback.
- Optionally use a configured Beyond Presence video agent.

## Technology

- Python 3.12 (for the FastAPI backend on Render)
- Python 3.11 (for local development and the Streamlit app)
- Streamlit
- FastAPI
- SQLite
- Groq for question generation when configured

## Run locally

### Setup

In PowerShell, from the project directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env` to enable Groq question generation. Without it, the app uses a fallback question plan. To use video mode, configure `BEYOND_PRESENCE_AGENT_ID`.

Keep `.env` private. Do not commit API keys, passwords, or other credentials to GitHub.

### Start the services

Start the API in one terminal:

```powershell
uvicorn app.main:app --reload
```

Start Streamlit in another terminal:

```powershell
streamlit run app/ui/streamlit_app.py
```

Open the app at [http://localhost:8501](http://localhost:8501). FastAPI's interactive documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Deployment

The Streamlit interface and FastAPI backend are separate services. Deploy the API to a host that provides a public HTTPS URL, then set the Streamlit app's Secrets to point to the API:

```toml
API_URL = "https://your-api.example.com/api/v1"
```

Configure provider credentials in the backend's environment variables. Streamlit Cloud does not start the FastAPI backend automatically.

## Privacy and limitations

- Resume PDFs are stored in the backend's configured storage directory. Deleting a session removes its database records and stored PDF.
- When Groq question generation is enabled, relevant resume text is sent to Groq to generate interview questions.
- Beyond Presence hosts video sessions; those conversations are not currently synchronized with local reports.
- Answer evaluation uses local heuristics; it is not an AI-powered assessment.
- Email verification and password recovery are not implemented. This project is a prototype, not a managed identity service.
