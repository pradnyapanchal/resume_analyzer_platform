# AI Resume Analyzer & Interview Prep Platform

Full-stack app: **React** frontend + **Django REST Framework** backend.
Features: PDF parsing → vector embeddings → ATS scoring → AI interview
question generation (ChatGPT and/or Llama) → interactive career chatbot.

```
resume_analyzer_platform/
├── backend/                  Django REST API
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example          <- copy to .env and add your keys
│   ├── core/                 Django project config (settings, urls, wsgi)
│   └── resumeapp/            The actual application
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       ├── admin.py
│       ├── migrations/0001_initial.py
│       └── utils/
│           ├── pdf_parser.py
│           ├── embeddings.py
│           ├── ats_scoring.py
│           ├── llm_service.py
│           ├── interview_generator.py
│           └── chatbot.py
└── frontend/                 React app
    ├── package.json
    ├── public/index.html
    └── src/
        ├── index.js / index.css
        ├── App.jsx
        ├── api/api.js
        └── components/
            ├── ResumeUpload.jsx
            ├── InterviewQuestions.jsx
            └── Chatbot.jsx
```

---

## 1. Quick start

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        
pip install -r requirements.txt

cp .env.example .env            # then open .env and add your OPENAI_API_KEY
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

### Frontend (in a second terminal)

```bash
cd frontend
npm install
npm start                       # http://localhost:3000
```

Open **http://localhost:3000**, upload a PDF resume, optionally paste a job
description, and go.

### Adding real API keys (required for AI features)

Open `backend/.env` (created from `.env.example`) and set at minimum:

```
OPENAI_API_KEY=sk-your-real-key-here
```

Get one at https://platform.openai.com/api-keys. Without it, PDF upload +
ATS scoring still work (those run locally, no key needed) — only the
**interview question generator** and **chatbot** need an LLM key, because
they call ChatGPT or Llama.

For Llama, the easiest path is a local **Ollama** server (free, no key):
```
brew install ollama          # or see https://ollama.com
ollama pull llama3
ollama serve                 # runs at http://localhost:11434
```
The `.env.example` file documents the alternative (Hugging Face Inference
API) if you'd rather not run Llama locally.

---

## 2. How each feature is implemented

| Feature | File(s) | How it works |
|---|---|---|
| PDF parsing | `resumeapp/utils/pdf_parser.py` | `pdfplumber` extracts text page by page; falls back to `PyPDF2` if a PDF is malformed. |
| Vector embeddings | `resumeapp/utils/embeddings.py` | `sentence-transformers` (`all-MiniLM-L6-v2`) runs **locally** — no API key needed — to embed resume & job-description text, so semantic scoring works even with zero API keys configured. |
| ATS scoring | `resumeapp/utils/ats_scoring.py` | Combines keyword overlap (40%) with embedding cosine similarity (60%) into one 0–100 score, plus matched/missing keyword lists and tips. Falls back to a general resume-quality heuristic if no job description is given. |
| Interview question generation | `resumeapp/utils/interview_generator.py` + `llm_service.py` | Builds a prompt from the resume text (+ optional JD), asks the chosen LLM for JSON-formatted questions, parses the response robustly (handles code-fenced JSON, falls back to line-splitting if parsing fails). |
| Chatbot | `resumeapp/utils/chatbot.py` | Keeps the resume text as a system-prompt "memory" and replays the last 10 turns of chat history so the LLM has context on every reply. |
| ChatGPT + Llama support | `resumeapp/utils/llm_service.py` | One function, `generate_chat_completion()`, routes to OpenAI's SDK or to Llama (via local Ollama or Hugging Face Inference API) based on the `provider` argument / `DEFAULT_LLM_PROVIDER` setting. |

---

## 3. Backend file-by-file explanation

- **`manage.py`** — Django's CLI entry point (`runserver`, `migrate`, etc). Boilerplate, unmodified logic.
- **`core/settings.py`** — All project configuration in one place: installed apps, CORS (so React on :3000 can call Django on :8000), database (SQLite for zero-setup dev), media file storage for uploaded PDFs, and the custom `OPENAI_API_KEY` / `LLAMA_*` settings read from `.env`.
- **`core/urls.py`** — Routes `/api/...` to `resumeapp.urls`, and serves uploaded PDFs from `/media/` in debug mode.
- **`core/wsgi.py`** — Standard Django WSGI entrypoint (used by production servers like gunicorn).
- **`resumeapp/models.py`** — Three tables: `Resume` (uploaded file + extracted text + score), `InterviewQuestion` (generated questions linked to a resume), `ChatMessage` (chat history linked to a resume).
- **`resumeapp/serializers.py`** — Converts those models to/from JSON for the API.
- **`resumeapp/views.py`** — The actual API endpoints (see table below). Each view is thin — it validates the request, calls into `utils/`, and returns a response.
- **`resumeapp/urls.py`** — Maps URL paths to the views above.
- **`resumeapp/admin.py`** — Registers models with Django's built-in admin site (visit `/admin/` after creating a superuser with `python manage.py createsuperuser`).
- **`resumeapp/migrations/0001_initial.py`** — Database schema migration matching `models.py` exactly, so `python manage.py migrate` creates the tables immediately without needing `makemigrations`.
- **`resumeapp/utils/pdf_parser.py`** — PDF → plain text extraction (see table above).
- **`resumeapp/utils/embeddings.py`** — Local embedding model + cosine similarity helper.
- **`resumeapp/utils/ats_scoring.py`** — Keyword + semantic scoring logic.
- **`resumeapp/utils/llm_service.py`** — Unified OpenAI/Llama chat-completion interface.
- **`resumeapp/utils/interview_generator.py`** — Prompt construction + JSON parsing for interview questions.
- **`resumeapp/utils/chatbot.py`** — Prompt construction for the chatbot, with resume context + chat history.

### API endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/resumes/upload/` | Upload a PDF (+ optional job description), get back extracted text + ATS score |
| GET | `/api/resumes/<id>/` | Fetch one resume's stored data |
| POST | `/api/resumes/<id>/rescore/` | Re-run ATS scoring with a different job description |
| GET / POST | `/api/resumes/<id>/interview-questions/` | List / generate AI interview questions |
| GET / POST | `/api/resumes/<id>/chat/` | Fetch chat history / send a chat message |

---

## 4. Frontend file-by-file explanation

- **`public/index.html`** — The single HTML page React mounts into.
- **`src/index.js`** — Boots React and renders `<App />`.
- **`src/index.css`** — All styling (dark theme, cards, tags, chat bubbles) — plain CSS, no framework needed.
- **`src/api/api.js`** — Every backend call lives here (via `axios`), so components never hardcode URLs.
- **`src/App.jsx`** — Top-level layout with 3 tabs: Upload & Score, Interview Prep, Chatbot. Tabs 2–3 unlock once a resume is uploaded.
- **`src/components/ResumeUpload.jsx`** — File picker + job-description textarea, calls `uploadResume()`, renders the ATS score, matched/missing keyword tags, and improvement tips.
- **`src/components/InterviewQuestions.jsx`** — Lets you pick ChatGPT or Llama and how many questions, calls `generateInterviewQuestions()`, renders each question with its category badge.
- **`src/components/Chatbot.jsx`** — Loads prior chat history on mount, sends new messages, renders a scrolling chat bubble UI.

---

## 5. Notes & next steps

- **No real API key is embedded in this project** — you must add your own to `backend/.env`. This is standard practice: never ship real secrets in source code or a zip file.
- SQLite is used for zero-config local dev. For production, swap the `DATABASES` block in `core/settings.py` for Postgres.
- Authentication is not included (all endpoints are open) — add DRF token/session auth before deploying publicly.
- The embedding model (`all-MiniLM-L6-v2`) downloads once (~90MB) the first time you run the backend and generate a score; it's cached locally afterward.
#   r e s u m e _ a n a l y z e r _ p l a t f o r m  
 #   r e s u m e _ a n a l y z e r _ p l a t f o r m  
 #   r e s u m e _ a n a l y z e r _ p l a t f o r m  
 