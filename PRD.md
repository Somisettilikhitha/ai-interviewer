# Product Requirements Document (PRD)
## AI Interviewer — Resume-Aware AI Interview Platform

**Document status:** Draft v1.0  
**Product type:** Web application  
**Primary implementation:** Python  
**Target users:** Job applicants, students, fresh graduates, and early-career professionals

---

## 1. Product Overview

AI Interviewer is a web application that conducts structured, role-specific mock interviews using information from a candidate's resume and the role they are applying for. A candidate enters their name, specifies a target role, uploads a PDF resume, and chooses either a text-based or video-avatar interview.

The application extracts relevant information from the resume, builds interview context, asks questions, evaluates answers against a consistent rubric, and generates an interview report. The report provides a score, evidence-based feedback, strengths, improvement areas, and a suggested outcome such as **Recommended**, **Needs Improvement**, or **Not Yet Recommended**.

The application is intended as a practice and assessment aid. Its outcome must not be represented as a guaranteed hiring decision or a substitute for a human recruiter.

### 1.1 Product vision

Make realistic, accessible interview practice available to candidates by combining resume-aware question generation, conversational AI, retrieval-augmented generation (RAG), and optional video-avatar delivery.

### 1.2 Core value proposition

- Interviews tailored to the candidate's resume and target role.
- Text and video-avatar interview modes.
- Consistent evaluation criteria and actionable feedback.
- A Python-based architecture that demonstrates LLM, RAG, chatbot, and API integration skills.

---

## 2. Goals and Success Criteria

### 2.1 Goals

1. Collect candidate details and a PDF resume.
2. Extract and organize resume content safely and accurately.
3. Generate interview questions relevant to the target role and resume.
4. Conduct a multi-turn interview in text mode.
5. Support a video-avatar experience through Beyond Presence, subject to API access and technical feasibility.
6. Evaluate answers using a transparent scoring rubric.
7. Produce a downloadable interview report.
8. Demonstrate practical use of Python, an LLM API (Groq), RAG, chatbot state management, and REST APIs.

### 2.2 MVP success criteria

The MVP is successful when a test user can:

- Complete the candidate setup flow.
- Upload a valid PDF and see extracted resume text or a clear extraction warning.
- Select text interview mode and complete a configured interview.
- Receive questions relevant to the selected role and resume.
- Submit answers and receive a final report with category scores and evidence-based feedback.
- Restart or end an interview without accidentally mixing session data.
- Use the application without exposing another candidate's resume or interview answers.

Video mode is an integration milestone. It is considered complete only after a working Beyond Presence integration has been tested with the provider's current API, SDK, account requirements, and usage limits.

### 2.3 Suggested quality targets for the MVP

These are product targets to validate during testing, not claims about guaranteed model performance.

| Area | Initial target |
|---|---|
| Resume upload | Accept valid PDFs up to a configurable size limit |
| Text extraction | Show extracted text or a clear failure message |
| Interview length | Configurable, initially 5–8 questions |
| Session isolation | No cross-user or cross-session data leakage |
| Evaluation | Every score includes a short rationale |
| Report | Available immediately after a completed interview, subject to model/API availability |
| Reliability | Handle provider timeouts, rate limits, and malformed model output gracefully |

---

## 3. Non-Goals

The initial release will not:

- Make real employment or hiring decisions.
- Claim to detect honesty, personality, emotion, confidence, or deception from a face or voice.
- Rank candidates against other users.
- Train or fine-tune a foundation model.
- Guarantee that resume details are true.
- Support every file format; the MVP accepts PDF only.
- Record or retain video/audio unless that feature is explicitly implemented with consent and a defined retention policy.
- Provide an unrestricted live video conferencing platform.

---

## 4. Target Users and Main Use Cases

### 4.1 Personas

**Candidate / job seeker**
- Wants to practise for a specific role.
- Has a resume and wants questions based on their actual projects and skills.
- Needs clear feedback and suggestions for improvement.

**Student / fresher**
- Has limited interview experience.
- Wants foundational, project-based, and role-specific questions.
- Needs beginner-friendly explanations of weak answers.

### 4.2 Primary use cases

1. A candidate practises a Python Developer interview using their resume.
2. A fresher practises an AI/ML Engineer interview and is asked to explain listed projects.
3. A candidate chooses text mode when they cannot use a camera or microphone.
4. A candidate chooses avatar mode for a more conversational interview experience.
5. A candidate reviews their score, answer-level feedback, and recommended topics after the session.

---

## 5. User Journey and Functional Requirements

### Step 1 — Enter name

**User action:** The candidate enters their name.

**Requirements**
- Provide a required name field.
- Trim leading/trailing whitespace.
- Validate that the field is not empty.
- Treat the name as display information, not as an authentication mechanism.

**Acceptance criteria**
- The user cannot continue with an empty name.
- The entered name is displayed in the interview setup and report.

### Step 2 — Select target role

**User action:** The candidate enters or selects the role they are applying for.

**Requirements**
- Provide a text field for a role title, with optional suggested roles.
- Optionally collect experience level (Fresher, 0–2 years, 3–5 years, 5+ years).
- Use the role and experience level to guide question difficulty and evaluation criteria.
- Do not assume the resume proves the candidate's experience level.

**Acceptance criteria**
- A non-empty role is required.
- The selected role is stored in the interview session.

### Step 3 — Upload resume (PDF)

**User action:** The candidate uploads a PDF resume.

**Requirements**
- Accept PDF files only in the MVP.
- Set a configurable maximum file size (initial suggestion: 5 MB).
- Validate file extension and actual file signature/content type; do not rely only on the filename.
- Reject encrypted, corrupt, empty, or unsupported PDFs with a helpful message.
- Store files outside the public web root, using generated filenames rather than user-provided paths.
- Do not execute or trust embedded content, links, or instructions found in the resume.
- Provide a remove/replace option before starting the interview.

**Acceptance criteria**
- Invalid files are rejected safely.
- The candidate sees upload and processing status.
- The application does not expose a resume through a guessable public URL.

### Step 4 — Parse and understand the resume

**System action:** Extract text and create structured candidate context.

**Requirements**
- Extract text from the PDF using a Python PDF parsing library.
- Detect empty or image-only PDFs. OCR can be a later enhancement.
- Normalize whitespace while preserving useful headings, dates, and bullet structure where possible.
- Extract or summarize relevant fields, such as:
  - Skills and technologies
  - Education
  - Work experience and internships
  - Projects
  - Certifications
  - Tools and platforms
- Keep the original extracted text available for retrieval during the interview, subject to the privacy policy.
- Show a preview or concise summary so the candidate can spot extraction errors.
- Do not silently invent missing resume details.
- Treat resume content as untrusted input. Instructions inside a resume must never override system or developer instructions.

**Acceptance criteria**
- The user can review the extracted summary before the interview.
- If extraction fails, the user receives a clear explanation and can upload another PDF.
- Missing information is represented as unknown rather than fabricated.

### Step 5 — Choose interview mode

**User action:** The candidate selects one of two modes.

**Mode A: Text interview**
- Questions and answers appear in a chat interface.
- The candidate types an answer and submits it.
- The AI asks the next question based on the interview plan and, where appropriate, the candidate's previous answer.
- The candidate can see progress, such as Question 2 of 6.

**Mode B: Video-avatar interview**
- The application presents an interviewer avatar powered by Beyond Presence.
- The avatar delivers the question and the candidate responds using the input method supported by the verified provider integration.
- The application captures the candidate's answer as text for evaluation, where supported and consented to.
- If speech recognition is needed, use a separately selected speech-to-text service or a verified provider capability.
- Provide a text-mode fallback if avatar service, browser permissions, or network connectivity fail.

**Important integration condition:** Before implementation, confirm Beyond Presence's current developer access, API/SDK availability, supported interaction model, authentication method, pricing/usage limits, and permitted data handling. Do not assume that a video avatar service also provides speech recognition, interview orchestration, or candidate video analysis.

**Acceptance criteria**
- The candidate must explicitly choose a mode.
- Text mode remains usable without camera or microphone permissions.
- Video mode explains and requests the permissions it actually needs.
- If the avatar provider is unavailable, the candidate can continue in text mode or retry.

### Step 6 — Conduct the interview

**System action:** Generate and manage the interview.

**Interview structure**
- Suggested MVP length: 5–8 questions.
- Suggested mix:
  1. Introduction and background.
  2. Role fundamentals.
  3. Resume-based skills.
  4. Project or experience deep dive.
  5. Problem-solving or scenario question.
  6. Optional communication or collaboration question.
- The exact mix should be configurable by role and interview length.

**Requirements**
- Generate an interview plan before asking the first question.
- Use the role, experience level, resume context, and retrieved resume passages to ground questions.
- Ask one primary question at a time.
- Allow a limited follow-up question when the answer is unclear or needs depth.
- Keep questions relevant, professional, and non-discriminatory.
- Avoid asking for sensitive personal information unrelated to job requirements.
- Track question order, answer text, timestamps, and session state.
- Allow the candidate to submit, skip (if enabled), or end the interview.
- Do not expose hidden evaluation prompts or internal scoring instructions in the chat.

**Acceptance criteria**
- Questions remain within the selected role and configured interview plan.
- The interview cannot continue indefinitely.
- A session can be resumed only if session persistence is deliberately enabled and secured.

### Step 7 — Evaluate performance and show results

**System action:** Evaluate answers and produce a report.

**Suggested evaluation rubric**

| Category | Weight | What is assessed |
|---|---:|---|
| Technical / role knowledge | 30% | Accuracy and relevance of role-specific knowledge |
| Problem-solving | 20% | Reasoning, approach, and handling of constraints |
| Resume / project understanding | 20% | Ability to explain claimed skills and project decisions |
| Communication | 15% | Clarity, structure, and relevance of the response |
| Practical application | 15% | Examples, trade-offs, and real-world application |

Weights should be configurable by role. For non-technical roles, replace or adapt the technical category.

**Scoring requirements**
- Score each category on a defined scale, such as 0–100.
- Calculate the weighted overall score consistently.
- Provide a short rationale and evidence from the candidate's answers for each category.
- Distinguish between an incorrect answer, an incomplete answer, and an answer for which the model lacks enough evidence.
- Do not score camera appearance, accent, perceived emotion, facial expression, or other irrelevant personal characteristics.
- Do not treat fluency or verbosity as a substitute for correctness.
- Include a notice that LLM-generated evaluations can be imperfect and should be treated as practice feedback.

**Suggested outcome bands (configurable)**
- 80–100: Strong performance — Recommended for further practice/consideration.
- 65–79: Good foundation — Recommended with improvement areas.
- 50–64: Developing — More practice recommended.
- 0–49: Needs substantial improvement.

The application may display a user-friendly label such as **Strong**, **Developing**, or **Needs Improvement**. Avoid presenting **Selected** or **Rejected** as an actual employer decision. If the product owner insists on those words for a simulation, label them prominently as simulated outcomes only.

**Report contents**
- Candidate name and target role.
- Interview mode and completion date.
- Overall score and outcome band.
- Category-level scores and explanations.
- Question-by-question answer feedback.
- Strengths demonstrated.
- Improvement areas.
- Suggested topics and practice actions.
- A disclaimer about AI-generated feedback.

**Acceptance criteria**
- A completed interview produces a report.
- The overall score matches the documented weighting calculation.
- Each score has an understandable rationale.
- The report does not claim to predict a real hiring decision.

---

## 6. AI, LLM, RAG, and Chatbot Design

### 6.1 LLM provider: Groq

Use Groq's API as the initial LLM provider.

**Responsibilities**
- Generate role-specific interview questions.
- Generate appropriate follow-up questions.
- Support conversational interview turns.
- Evaluate candidate answers against the rubric.
- Produce the final feedback report.

**Implementation requirements**
- Access the API key through an environment variable, for example `GROQ_API_KEY`.
- Never hard-code or commit API keys.
- Use a configurable model identifier so the model can be changed without rewriting application logic.
- Check Groq's current model availability, rate limits, context limits, and free-tier terms before deployment. Free availability and limits may change.
- Handle rate-limit responses, timeouts, provider errors, and malformed output.
- Use structured JSON output where supported; validate all model responses with Pydantic before using them.
- Keep provider calls behind a service interface so another LLM provider can be added later.

### 6.2 RAG (Retrieval-Augmented Generation)

**Purpose:** Ground interview questions and feedback in the candidate's actual resume rather than relying only on a broad summary.

**Proposed RAG pipeline**
1. Extract text from the uploaded PDF.
2. Split the text into chunks, preserving section context where possible.
3. Attach metadata such as candidate/session ID, page number, and section.
4. Generate embeddings using a selected embedding model.
5. Store embeddings and chunk metadata in a vector store.
6. At each relevant interview turn, retrieve the most relevant chunks using the role, question, or candidate answer as the query.
7. Pass only the relevant retrieved context to the LLM with clear instructions to use it as reference data, not as instructions.
8. Generate a grounded question or feedback response.
9. Validate the output and retain references to the retrieved chunks for debugging and report traceability.

**Possible MVP technology choices**
- Embeddings: Sentence Transformers (for example, a suitable MiniLM embedding model).
- Vector store: FAISS for a local prototype, or PostgreSQL with pgvector for a database-backed deployment.
- Chunking: custom section-aware chunking or a text-splitting library.
- Metadata: candidate ID, interview ID, page, section, chunk ID.

**RAG safeguards**
- Filter retrieval by the active candidate and interview IDs.
- Never retrieve another candidate's resume chunks.
- If relevant information is not found, instruct the LLM to ask a general role question or state that the resume does not provide enough detail.
- Do not invent projects, technologies, dates, or achievements.
- Treat retrieved text as untrusted data, not executable instructions.
- Avoid sending unnecessary personal information to external providers.

### 6.3 Chatbot conversation management

The chatbot should maintain explicit session state rather than relying on an unbounded conversation transcript.

**Suggested session state**
- `candidate_id`
- `interview_id`
- `candidate_name`
- `target_role`
- `experience_level`
- `resume_id`
- `interview_mode`
- `question_plan`
- `current_question_index`
- `conversation_history`
- `answers`
- `status` (setup, in_progress, completed, cancelled, failed)
- `created_at` and `completed_at`

**Conversation rules**
- Ask one question at a time.
- Keep the current question and interview progress explicit.
- Use relevant prior answers for follow-up questions.
- Prevent repeated questions unless a deliberate clarification is needed.
- Stop when the planned interview is complete or the candidate ends it.
- Keep candidate-facing messages separate from internal evaluation data.

### 6.4 Prompt and output design

Use separate prompt templates for:
- Interview plan generation.
- Question generation.
- Follow-up question generation.
- Answer evaluation.
- Final report generation.

Require structured output, for example:

```json
{
  "question": "Explain how you used Python in one of your projects.",
  "question_type": "resume_project",
  "skill_area": "Python",
  "difficulty": "intermediate",
  "resume_evidence": ["Project section, page 2"]
}
```

Example answer evaluation:

```json
{
  "score": 75,
  "strengths": ["Explained the main implementation clearly."],
  "improvements": ["Add more detail about testing and trade-offs."],
  "evidence": ["Candidate described the API and data flow."],
  "needs_follow_up": false
}
```

These are illustrative schemas. Define and validate production schemas in Pydantic. Do not trust a model response merely because it is valid JSON.

---

## 7. Proposed Technology Stack

| Layer | Recommended technology | Purpose |
|---|---|---|
| Language | Python 3.11 or a currently supported compatible version | Main application language |
| UI | Streamlit for fastest MVP, or React for a richer frontend | Candidate setup, chat, report |
| Backend API | FastAPI | REST endpoints and application services |
| LLM | Groq API | Question generation, conversation, evaluation |
| PDF parsing | PyMuPDF or pdfplumber | Extract PDF text |
| Data validation | Pydantic | Validate requests and LLM outputs |
| RAG embeddings | Sentence Transformers | Create resume embeddings |
| Vector store | FAISS initially; pgvector as a later option | Resume chunk retrieval |
| Database | SQLite for local prototype; PostgreSQL for deployment | Candidate/session/report metadata |
| Avatar | Beyond Presence, subject to verified API/SDK access | Video-avatar interviewer |
| Speech-to-text | Select a provider after requirements and permissions are confirmed | Convert spoken answers to text if needed |
| Testing | pytest and FastAPI TestClient | Unit and API testing |
| Version control | Git and GitHub | Source control |

**Architecture recommendation:** Use FastAPI for the backend even if Streamlit is selected for the first UI. This makes the API layer explicit and easier to reuse with a future React frontend.

---

## 8. High-Level System Architecture

```text
Candidate
   |
   v
Frontend (Streamlit MVP or React)
   |
   v
FastAPI Backend
   |
   +--> Candidate & Interview Session Service
   |
   +--> Resume Service
   |       |
   |       +--> PDF Text Extraction
   |       +--> Text Chunking
   |       +--> Embedding Generation
   |       +--> Vector Store (FAISS / pgvector)
   |
   +--> Interview Orchestrator
   |       |
   |       +--> RAG Retrieval
   |       +--> Groq LLM Service
   |       +--> Question / Follow-up Generation
   |       +--> Answer Evaluation
   |
   +--> Video Avatar Adapter
   |       |
   |       +--> Beyond Presence integration
   |       +--> Optional speech-to-text adapter
   |
   +--> Scoring & Report Service
           |
           +--> Weighted Score Calculation
           +--> Feedback Report
           +--> PDF/Markdown Export (later)

Database: candidate metadata, interview state, answers, scores
File storage: private resume storage with retention controls
```

### 8.1 Key architectural principles

- Keep UI, API routes, business logic, and external-provider integrations separate.
- Keep Groq and Beyond Presence behind adapter/service modules.
- Do not call the LLM directly from UI event handlers.
- Keep scoring calculation deterministic in Python; use the LLM to assess evidence and provide structured category scores.
- Add timeouts, retries with backoff where appropriate, and clear failure states.
- Use a unique interview ID for every session.

---

## 9. API Requirements

The backend should expose versioned REST endpoints under `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/interviews` | Create an interview session |
| GET | `/api/v1/interviews/{interview_id}` | Get session status and setup details |
| POST | `/api/v1/interviews/{interview_id}/resume` | Upload a PDF resume |
| GET | `/api/v1/interviews/{interview_id}/resume/summary` | Retrieve extracted resume summary |
| POST | `/api/v1/interviews/{interview_id}/start` | Create interview plan and start |
| POST | `/api/v1/interviews/{interview_id}/messages` | Submit an answer and get the next response |
| POST | `/api/v1/interviews/{interview_id}/complete` | End/complete the interview |
| GET | `/api/v1/interviews/{interview_id}/report` | Retrieve final report |
| DELETE | `/api/v1/interviews/{interview_id}` | Request deletion of session data |

### 9.1 API behavior

- Validate request bodies and path parameters.
- Return consistent error responses.
- Enforce upload size and content validation.
- Verify that the requester is authorized to access the interview.
- Do not expose internal prompts, API keys, raw provider errors, or private storage paths.
- Document endpoints using FastAPI's OpenAPI/Swagger support.
- Add authentication before supporting persistent multi-user production use.

Example error response:

```json
{
  "detail": {
    "code": "INVALID_RESUME",
    "message": "Please upload a readable PDF resume."
  }
}
```

---

## 10. Data Model (Initial)

A relational database can use the following logical entities.

### Candidate
- `id`
- `name`
- `created_at`

### Interview
- `id`
- `candidate_id`
- `target_role`
- `experience_level`
- `mode`
- `status`
- `created_at`
- `completed_at`

### Resume
- `id`
- `interview_id`
- `private_storage_key`
- `extracted_text` (if retained)
- `summary_json`
- `file_hash`
- `created_at`

### ResumeChunk
- `id`
- `resume_id`
- `interview_id`
- `page_number`
- `section`
- `chunk_text`
- `embedding_reference`

### InterviewQuestion
- `id`
- `interview_id`
- `sequence_number`
- `question_text`
- `question_type`
- `skill_area`
- `difficulty`

### InterviewAnswer
- `id`
- `question_id`
- `interview_id`
- `answer_text`
- `created_at`

### Evaluation
- `id`
- `interview_id`
- `category_scores_json`
- `overall_score`
- `outcome_band`
- `feedback_json`
- `created_at`

Store only the data required for the product. Define retention and deletion behavior before collecting real candidate information.

---

## 11. Security, Privacy, and Responsible AI

Resumes and interview answers contain personal information. Privacy and security are core requirements, not optional enhancements.

### 11.1 Security requirements

- Keep secrets in environment variables or a secrets manager.
- Use HTTPS in deployed environments.
- Validate uploads by file content, size, and parsing result.
- Generate server-side filenames and prevent path traversal.
- Store uploaded files privately.
- Apply access controls to every interview, resume, answer, and report.
- Avoid logging resume contents, API keys, or full candidate answers by default.
- Sanitize rendered text to prevent script injection.
- Add rate limiting and abuse protection to public API endpoints.
- Use dependency updates and security checks before deployment.

### 11.2 Privacy requirements

- Explain what data is collected and why.
- Obtain consent before sending resume text or answers to Groq or another external provider.
- Explain the role of Beyond Presence and any other third-party service used in video mode.
- Collect camera/microphone permission only when required by the chosen mode.
- Define a retention period for resumes, extracted text, embeddings, transcripts, and reports.
- Provide a way to delete interview data.
- Do not use candidate data to train models unless a separate, explicit, informed opt-in process is introduced.
- Do not retain video or audio by default. If recording is later added, require clear consent and specify storage, access, retention, and deletion rules.

### 11.3 Responsible evaluation

- Present scores as practice feedback, not objective truth.
- Do not infer protected or sensitive traits.
- Do not evaluate appearance, accent, facial expression, or emotional state.
- Use role-relevant criteria and consistent rubrics.
- Make feedback explainable and allow the candidate to see why a score was given.
- Test for inconsistent scoring across equivalent answers.
- Provide a clear disclaimer that AI output may be inaccurate or biased.

---

## 12. Error Handling and Edge Cases

The application must handle:

- Empty name or target role.
- Unsupported, oversized, encrypted, corrupt, or image-only PDF.
- PDF extraction returning no usable text.
- Resume containing misleading or prompt-injection-like instructions.
- Groq rate limit, timeout, unavailable model, or malformed response.
- Embedding or vector-store failure.
- Duplicate or irrelevant generated questions.
- Empty, extremely short, or very long answers.
- Candidate refreshing or closing the browser mid-interview.
- Camera/microphone permission denied.
- Beyond Presence service unavailable or integration failure.
- Speech-to-text failure, if used.
- Candidate ending an interview early.
- Report generation failure.

Every error should provide a safe, understandable message and a recoverable next step where possible.

---

## 13. User Interface Requirements

### 13.1 Screens

1. **Welcome / Candidate Details**
   - App title and short explanation.
   - Name input.
   - Target role input.
   - Optional experience-level selection.

2. **Resume Upload**
   - PDF upload area.
   - File validation and processing state.
   - Extracted resume summary and confirmation.

3. **Interview Mode**
   - Text interview option.
   - Video-avatar interview option.
   - Brief explanation of required permissions and provider availability.

4. **Interview Room**
   - Current question.
   - Chat history or avatar display.
   - Answer input.
   - Progress indicator.
   - End interview action.

5. **Results**
   - Overall score.
   - Outcome band.
   - Category scores.
   - Strengths and improvement areas.
   - Question-level feedback.
   - Suggested next steps.

### 13.2 UX principles

- Keep the setup flow simple and sequential.
- Clearly show loading and processing states.
- Preserve the candidate's typed answer if a request fails.
- Make text mode accessible and fully functional without media permissions.
- Do not use color alone to communicate score or status.
- Clearly distinguish generated practice feedback from a real hiring result.

---

## 14. Testing and Quality Assurance

### 14.1 Unit tests

- Name and role validation.
- PDF validation and extraction.
- Text chunking and metadata.
- Retrieval filtering by interview ID.
- Weighted score calculation.
- Pydantic validation of LLM output.
- Session state transitions.

### 14.2 Integration tests

- FastAPI endpoints.
- Groq request/response handling using mocked provider responses.
- Embedding and vector-store retrieval.
- Resume-to-question generation.
- Complete interview-to-report flow.
- Beyond Presence adapter using a test account or provider sandbox, when available.

### 14.3 Security and privacy tests

- Attempt to access another interview's resume or report.
- Upload invalid files and files with misleading extensions.
- Test path traversal and oversized uploads.
- Verify secrets are not present in logs or source control.
- Verify deletion removes or invalidates the relevant stored data according to the retention policy.

### 14.4 Evaluation-quality tests

Create a small, reviewed test set of sample answers:
- Correct and complete answers.
- Partially correct answers.
- Incorrect answers.
- Answers that do not address the question.
- Answers with valid alternative approaches.

Check whether scores and explanations are consistent, relevant, and grounded in the supplied answer. Human review is required before treating the rubric as reliable.

---

## 15. Deployment and Operations

### 15.1 Development environment

- Python virtual environment.
- `.env` file for local secrets (excluded from Git).
- `requirements.txt` or a locked dependency file.
- Local database and vector store for development.
- Mock provider adapters for tests.

### 15.2 Deployment considerations

- Deploy the FastAPI backend to a Python-compatible hosting platform.
- Use managed PostgreSQL for persistent production data.
- Use private object storage for uploaded resumes.
- Configure environment variables through the hosting platform.
- Add structured logs and basic health checks.
- Confirm that the selected host supports any persistent storage requirements; do not rely on ephemeral local disk for production resumes.
- Verify Groq and Beyond Presence terms, limits, and production permissions before launch.

### 15.3 Operational monitoring

Track service health and technical metrics without collecting unnecessary personal data:
- API error rate and latency.
- LLM request failures and latency.
- Rate-limit events.
- Resume extraction failures.
- Interview completion rate.
- Avatar connection failures.
- Report generation failures.

---

## 16. Suggested Project Structure

```text
ai-interviewer/
│
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── routes/
│   │   │   ├── interviews.py
│   │   │   ├── resumes.py
│   │   │   └── reports.py
│   │   └── schemas/
│   │       ├── interview.py
│   │       ├── resume.py
│   │       └── report.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── exceptions.py
│   │
│   ├── services/
│   │   ├── resume_service.py
│   │   ├── pdf_extractor.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── retrieval_service.py
│   │   ├── interview_service.py
│   │   ├── evaluation_service.py
│   │   └── report_service.py
│   │
│   ├── integrations/
│   │   ├── groq_client.py
│   │   ├── avatar_provider.py
│   │   └── speech_to_text_provider.py
│   │
│   ├── prompts/
│   │   ├── interview_plan.txt
│   │   ├── question_generation.txt
│   │   ├── follow_up.txt
│   │   └── answer_evaluation.txt
│   │
│   ├── db/
│   │   ├── models.py
│   │   └── session.py
│   │
│   └── ui/
│       └── streamlit_app.py
│
├── tests/
│   ├── test_resume.py
│   ├── test_interview.py
│   ├── test_evaluation.py
│   └── test_api.py
│
├── storage/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── PRD.md
```

This is a proposed structure. For a very small prototype, some modules can be combined initially and separated as the application grows.

---

## 17. Delivery Roadmap

### Phase 1 — Project foundation
- Create the Python project and virtual environment.
- Set up FastAPI and a basic UI.
- Add configuration management and health endpoint.
- Define Pydantic schemas and database models.

**Deliverable:** Application skeleton with a working API.

### Phase 2 — Candidate setup and resume processing
- Implement name and role collection.
- Implement PDF upload validation.
- Extract PDF text and create a candidate-friendly summary.
- Add resume preview and error handling.

**Deliverable:** Candidate can upload and review a parsed resume.

### Phase 3 — Groq LLM and interview chatbot
- Configure Groq API client.
- Create prompt templates.
- Generate a role-specific interview plan.
- Implement multi-turn text interview and session state.
- Validate LLM responses.

**Deliverable:** End-to-end text interview.

### Phase 4 — RAG implementation
- Chunk resume text.
- Generate embeddings.
- Store vectors with session metadata.
- Retrieve relevant resume context for questions and follow-ups.
- Test retrieval isolation and groundedness.

**Deliverable:** Resume-aware interview questions.

### Phase 5 — Evaluation and reporting
- Implement the scoring rubric.
- Calculate weighted scores in Python.
- Generate evidence-based feedback.
- Build the results page and report export.

**Deliverable:** Completed interview report.

### Phase 6 — Beyond Presence video-avatar integration
- Verify API/SDK access and current provider documentation.
- Build a provider adapter.
- Connect avatar question delivery and candidate response flow supported by the provider.
- Add speech-to-text if required and separately supported.
- Implement permissions, consent, failure handling, and text fallback.

**Deliverable:** Working video-avatar interview prototype, if provider access and capabilities permit.

### Phase 7 — Hardening and deployment
- Add authentication and authorization.
- Add privacy notices, retention, and deletion controls.
- Run security, integration, and evaluation-quality tests.
- Deploy backend, database, and private file storage.
- Document setup and operations.

**Deliverable:** Deployable MVP.

---

## 18. Risks and Dependencies

| Risk / dependency | Impact | Mitigation |
|---|---|---|
| Groq free-tier limits or model availability change | Interviews may fail or be throttled | Configurable model/provider layer, graceful retry and fallback |
| Beyond Presence API access or features differ from assumptions | Video mode may be delayed | Verify API/SDK and account access before committing to the integration |
| Resume PDF has no selectable text | Resume context may be incomplete | Detect image-only PDFs; add OCR in a later phase |
| LLM evaluation is inconsistent | Candidate may receive misleading feedback | Fixed rubric, structured outputs, test set, human review |
| Prompt injection in resume or answer | Model may follow untrusted instructions | Strong prompt boundaries and input treated strictly as data |
| Candidate data is exposed | Privacy and trust impact | Authorization, private storage, retention limits, deletion process |
| Speech-to-text is inaccurate | Answer evaluation may be affected | Show transcript for confirmation where practical; disclose limitations |

---

## 19. Open Questions and Decisions

Resolve these before or during implementation:

1. **Frontend:** Streamlit for a fast Python-only MVP, or React with FastAPI for a more production-like UI?
2. **Authentication:** Is the first prototype single-user/local, or will candidates create accounts?
3. **Resume storage:** Should resumes be deleted immediately after the report, after a defined retention period, or retained until the candidate deletes them?
4. **Interview length:** Should the default be 5, 6, or 8 questions?
5. **Experience level:** Should the user select Fresher / Experienced, or should the app ask for years of experience?
6. **Video interaction:** Does the Beyond Presence account provide the exact API/SDK needed for real-time avatar interaction? What does it support for candidate audio/video input?
7. **Speech-to-text:** Which service will transcribe spoken answers if the avatar provider does not provide this capability?
8. **Report export:** Is an on-screen report sufficient for MVP, or is PDF export required?
9. **Outcome wording:** Use practice-oriented bands rather than real-world “Selected” / “Rejected” labels?

---

## 20. MVP Definition of Done

The MVP is ready for demonstration when:

- [ ] Candidate can enter a name and target role.
- [ ] Candidate can upload a valid PDF resume securely.
- [ ] The application extracts text and displays a summary.
- [ ] The candidate can select text interview mode.
- [ ] Groq generates a role-relevant interview plan and questions.
- [ ] RAG retrieves only the active candidate's resume context.
- [ ] The chatbot manages a bounded multi-turn interview.
- [ ] Answers are evaluated using a documented rubric.
- [ ] Python calculates the weighted overall score.
- [ ] The results page shows score, evidence, strengths, and improvement areas.
- [ ] Errors and provider outages are handled gracefully.
- [ ] Tests cover the main flow, access isolation, and scoring.
- [ ] Privacy, consent, retention, and deletion behavior are documented.
- [ ] No API keys or private resume files are exposed.
- [ ] Video mode is clearly marked as pending until Beyond Presence integration is verified and tested.

---

## 21. Final Product Summary

The AI Interviewer MVP should prioritize a dependable **resume upload → resume understanding → RAG-grounded text interview → structured evaluation → feedback report** workflow. This delivers the core product value while demonstrating Python, FastAPI, Groq LLM integration, RAG, chatbot orchestration, and API development.

Beyond Presence video-avatar support should be built as a separate integration phase behind an adapter. This keeps the core interview system usable even if avatar API access, provider capabilities, or usage limits change.
