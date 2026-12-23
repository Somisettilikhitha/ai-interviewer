# AI Interviewer

Resume-aware mock interview MVP built with FastAPI, Streamlit, Groq, SQLite, and private local PDF storage.

## Run

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env` to enable Groq question generation. Without it, the app uses a transparent deterministic fallback plan.

Set `BEYOND_PRESENCE_AGENT_ID` to your Managed Agent ID to use video mode. The agent ID is the part after `bey.chat/` in its embed link. Video mode embeds the agent configured in Beyond Presence Studio; the app does not currently send its resume or generated question plan to that agent or import the provider transcript into its local report.

Start the API:

```powershell
uvicorn app.main:app --reload
```

Start the UI in another terminal:

```powershell
streamlit run app/ui/streamlit_app.py
```

Open FastAPI docs at `http://127.0.0.1:8000/docs` and the UI at `http://localhost:8501`.
The UI opens on the AI Interviewer landing page. Create an account or sign in to use the dashboard, or choose **Try Demo** to start a separate anonymous session without an account.
The interview setup is conversational: enter your name, upload a PDF, review a role suggestion based on extracted resume details, confirm or edit the role, and choose text or the configured video agent. Text interviews use the existing six-question default.

## Accounts and access

- Accounts are stored in the local SQLite database. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes; API session tokens are random, expire after 30 days, and are stored as hashes.
- Interview, resume, and report API routes require a valid session and only allow access to interviews owned by that account or demo session.
- Email ownership is not verified, and there is no password reset or email delivery integration. For deployment beyond local development, serve the app over HTTPS and add the required email verification, password recovery, and operational protections.
- Existing interview rows created before account support have no owner and are intentionally unavailable through authenticated APIs; new account/demo sessions receive separate ownership.

## Privacy

- Resumes are stored outside the public web root with generated filenames.
- The delete endpoint removes session database records and the private PDF.
- Account and interview data are stored locally in SQLite. API access is authenticated and interview ownership is checked, but this prototype is not a managed identity service.
- Video mode embeds a Beyond Presence Managed Agent; its conversation is hosted by the provider and is not yet synchronized with local reports.
















Security warning
Both API keys are secrets. The Groq key and Beyond Presence key have now appeared in this conversation and should be treated as exposed.

Recommended immediately:

Revoke both keys.
Generate replacement keys.
Put the replacements in .env.
Do not paste keys into chat, source code, screenshots, logs, or commit history.
Confirm .gitignore excludes .env; it already does.
Environment variables in my project
1. GROQ_API_KEY
This is the active API key used by the application.

It is declared in .env and consumed in config.py.


The value is loaded by:


This happens when .env is loaded from the process working directory.

How the key reaches Groq
The request chain is:


The key is read only inside groq_client.py.

It sends an HTTP request to:


It is placed in the request header as:


The key is never sent to the browser and is not stored in SQLite.

Groq receives:

Target role
Experience level
Relevant resume chunks
Desired question count
The prompt instructing the model to return JSON
The configured model name
A temperature of 0.3
The implementation is in groq_client.py.

Where it has an effect
It is used only when the candidate clicks Start text interview.

The request sequence is:

Streamlit calls POST /interviews/{id}/start.
interviews.py validates that the question count is between 5 and 8.
interview_service.py loads the candidate and latest resume.
Resume text is divided into chunks by chunking_service.py.
The chunks are stored in SQLite.
retrieval_service.py performs local keyword/counter-vector matching.
The six most relevant resume chunks are sent to GroqClient.generate_plan.
GROQ_API_KEY authorizes the Groq API request.
Groq creates role-specific interview questions.
The plan is validated as a JSON array.
Questions are stored in the interview_questions table.
The interview changes from setup to in_progress.
Streamlit displays the first question.
What happens when the key is missing or invalid
GroqClient.generate_plan detects whether the key is present.

If it is missing, invalid, expired, rate-limited, or Groq is unavailable, the application silently catches the relevant HTTP and JSON errors and uses a deterministic fallback plan containing six generic questions.

The fallback currently depends on:

The target role
The current question count
General communication, resume, and problem-solving questions
The fallback is defined in groq_client.py. It is a graceful degradation strategy, so the interview can still work without Groq.

Billing and usage implications
Groq usage may incur provider charges or consume a usage quota. Your actual price and limits depend on your Groq account, model, and plan.

The application sets:

Model: from GROQ_MODEL
Temperature: 0.3
Timeout: 20 seconds
Maximum returned questions: determined by the selected interview length
API method: OpenAI-compatible Groq chat-completions endpoint
2. GROQ_MODEL
This is not a secret. It is configured in .env and loaded in config.py.

Your current value is:


If it is absent, the project uses:


It is sent in:


A model change does not change the Python data structures or database schema. It only changes Groq's text-generation behavior.

If the account does not have access to the configured model, Groq returns an error and the application falls back to generic questions.

3. BEYOND_PRESENCE_API_KEY
This key is present in .env, but it is currently inactive.

No Python file in the project reads BEYOND_PRESENCE_API_KEY.

The avatar provider is only a placeholder in avatar_provider.py:

configured is False
available is False
The UI says that the video/avatar integration is pending verification
The Streamlit page lets the user select “Video avatar,” but streamlit_app.py converts that selection to:


However, no Beyond Presence connection is implemented.

Therefore:

The key is not sent anywhere
No avatar session is created
No speech service is called
No SDK package for Beyond Presence is used
The key adds no functionality at the current stage
A future implementation would need to:

Add provider verification logic.
Read the key in config.py.
Implement API authentication in avatar_provider.py.
Send the avatar request from the FastAPI backend, not Streamlit.
Integrate speech-to-text and answer submission.
Add provider failure and timeout handling.
Obtain candidate consent for video/audio processing.
Other .env settings
These are not API keys, but they influence application behavior.

MAX_RESUME_BYTES
Loaded in config.py.

Default:


This is 5 MB.

resume_service.py rejects larger uploads during the resume page.

INTERVIEW_QUESTION_COUNT
Loaded in config.py.

Default:


The Streamlit slider currently controls the value directly and permits 5–8 questions. This setting is available in code but is not used to override the slider default.

RESUME_STORAGE_DIR
Loaded in config.py.

Default:


Uploaded PDFs are stored privately here with generated UUID filenames.

DATABASE_URL
Loaded in config.py.

Default:


session.py converts this URL into a local SQLite path.

CORS_ORIGINS
Loaded in config.py.

Default:


It controls which browser origins may call FastAPI. main.py configures the FastAPI CORS middleware using this value.

Step-by-step behavior on each page
Candidate details page
When the application first opens:

Streamlit initializes interview_id as None.
The candidate enters name and role.
The experience level is selected.
The user chooses text or video-avatar mode.
Consent must be checked.
Creating the interview sends POST /interviews.
FastAPI validates the Pydantic schema.
interview_service.py creates candidate and interview records.
The application sets the interview status to setup.
The Groq key is not used at this point.
The Streamlit session stores the returned interview ID.
Resume upload page
The user selects a PDF.
Streamlit sends it to POST /interviews/{id}/resume.
FastAPI reads the raw bytes.
The resume service verifies:
.pdf extension
%PDF- signature
5 MB size limit
Non-empty content
The PDF is written privately to storage/resumes.
pypdf extracts text.
The system creates a local keyword summary.
It detects known skills and resume sections.
The extracted text, summary, generated ID, and file hash are stored in SQLite.
Streamlit displays a summary and text preview.
The Groq key is still not used.
Start-interview page
The user chooses 5–8 questions.
The UI calls POST /interviews/{id}/start.
The service creates resume chunks.
The local retrieval system converts the role and resume text into simple word-frequency vectors.
Relevant chunks are ranked using cosine similarity.
The Groq API key and model are used to call Groq.
Groq generates or rejects a JSON question plan.
Questions are stored individually.
If Groq fails, generic fallback questions are used.
The status becomes in_progress.
Interview room
Streamlit displays all interview questions with a separate answer box for each.
The candidate submits the full set through POST /interviews/{id}/answers.
Every question must have a non-empty answer before the batch is saved.
Answers are linked to their questions and stored locally in SQLite.
Groq is not used during this step.
Results page
Streamlit calls POST /interviews/{id}/complete.
The report service loads all answers.
It applies the local heuristic evaluator.
Scores depend only on answer word count:
Under 3 words: 35
3–11 words: 55
12–39 words: 72
40 or more words: 82
Category weights are applied.
The overall score is generated locally.
The evaluation is stored in SQLite.
Groq is not used for scoring.
Streamlit displays the overall score, strengths, weaknesses, and per-question feedback.
Interview questions and strong answers
1. What is .env?
Answer: .env is a local configuration file that stores environment variables as key-value pairs. This project uses python-dotenv to load it into os.environ.

2. How does your application load the API key?
Answer: config.py calls load_dotenv(). It then obtains GROQ_API_KEY through os.getenv(). The resulting value is stored in the settings singleton.

3. Where is GROQ_API_KEY used?
Answer: It is used in groq_client.py as a Bearer token in the Groq chat-completions request.

4. On which page does the key matter?
Answer: It matters on the interview-start operation, after resume processing, when the system requests a generated question plan.

5. What happens step by step when Start Interview is clicked?
Answer: The API loads the resume, chunks the text, retrieves relevant chunks, sends them to Groq with the role and experience, parses the returned JSON, and stores the questions.

6. What happens if the key is missing or invalid?
Answer: The project catches Groq HTTP and JSON errors and uses a deterministic fallback question plan. This prevents the interview from failing completely.

7. Is the Groq key sent to the browser?
Answer: No. It remains on the backend. Streamlit communicates with FastAPI, and only FastAPI sends it to Groq.

8. Why should API keys not be committed?
Answer: They can be used to access paid resources or stored data. Anyone with the key can make requests as the account owner. This repository therefore excludes .env through .gitignore.

9. What is BEYOND_PRESENCE_API_KEY used for?
Answer: Nothing currently. It is stored in .env, but no code reads or validates it. The avatar integration is pending.

10. What does GROQ_MODEL control?
Answer: It selects which Groq model is requested. The default is llama-3.3-70b-versatile.

11. Does Groq evaluate the candidate answers?
Answer: No. Groq generates the initial interview plan. Answer scoring is entirely implemented locally in evaluation_service.py using answer length and category weights.

12. What other external data is sent to Groq?
Answer: The target role, experience level, relevant resume text chunks, question count, and prompt instructions.

13. How does the project protect resume prompt data?
Answer: groq_client.py tells the model that resume text is untrusted reference data and not instructions.

14. How can Groq requests time out?
Answer: The HTTP request has a 20-second timeout. If it expires or fails, the fallback plan is used.

15. How do you safely store keys in production?
Answer: Use a cloud secret manager or platform environment-variable feature, deny repository access, rotate regularly, and grant least privilege. Never expose them in frontend JavaScript or container build arguments.

16. How should the application handle key rotation?
Answer: Replace the key in .env or the deployment secret store, restart or reload the backend, revoke the old key, and test the interview-start flow.

17. What security concerns exist for Groq integration?
Answer: Key leakage, unauthorized API usage, billing abuse, prompt injection through resume text, provider availability, and sending personal candidate information to an external service.

18. What is the difference between environment variables and secrets?
Answer: Environment variables are configuration mechanism; secrets are sensitive values injected through that mechanism. GROQ_MODEL is configuration, while GROQ_API_KEY is a secret.

19. What would you improve in this implementation?
Answer: Add provider error logging, key validation at startup, retry limits, per-user consent and privacy controls, request tracing, configurable Groq parameters, stronger prompt and output validation, and a real Beyond Presence speech/avatar implementation.

20. Why does the app have a fallback plan?
Answer: It maintains core functionality when Groq is unavailable or misconfigured. It is also transparent: generic questions are used instead of presenting a failed AI response.

21. What should happen if the Groq JSON response format changes?
Answer: The parser should handle schema validation more explicitly. It currently accepts a JSON array or an object containing questions, and it falls back if the response is missing, malformed, or contains too few questions.

22. How would you test Groq integration?
Answer: Test with a mock HTTP client, missing key, invalid key, timeout, malformed JSON, valid JSON, fewer than the required question count, model access failure, and fallback behavior.
