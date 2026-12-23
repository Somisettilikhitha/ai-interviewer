import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.groq_model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.beyond_presence_agent_id = os.getenv(
            "BEYOND_PRESENCE_AGENT_ID", "ae5c3ed2-9ab6-48a4-8354-36a09ad366a3"
        ).strip()
        self.max_resume_bytes = int(os.getenv("MAX_RESUME_BYTES", str(5 * 1024 * 1024)))
        self.default_question_count = int(os.getenv("INTERVIEW_QUESTION_COUNT", "6"))
        self.storage_dir = Path(os.getenv("RESUME_STORAGE_DIR", "storage/resumes"))
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///data/app.db")
        self.cors_origins = [value.strip() for value in os.getenv("CORS_ORIGINS", "*").split(",")]


settings = Settings()
