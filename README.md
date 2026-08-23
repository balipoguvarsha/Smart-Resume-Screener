# 📄 Smart Resume Screener

> An intelligent, production-grade candidate screening and ranking system combining **deterministic rule-based baseline matching (30%)** with **deep LLM semantic reasoning (70%)** for multi-candidate evaluation.

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-6+-646CFF.svg)](https://vitejs.dev/)
[![SQLite](https://img.shields.io/badge/Database-SQLite%20%7C%20SQLAlchemy-003B57.svg)](https://www.sqlalchemy.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📌 Problem Statement

Traditional hiring screening tools suffer from two major flaws:
1. **Keyword-Only ATS Systems**: Fail to recognize synonymous technologies, transferrable skills, or context (e.g. failing to understand that `PostgreSQL` satisfies a `relational database` requirement).
2. **Pure LLM Wrappers**: Suffer from hallucination, lack of deterministic reproducibility, non-transparent scoring, and vulnerability to prompt bias.

---

## 🎯 Objective & Solution

**Smart Resume Screener** solves this by establishing a rigorous dual-engine pipeline:
- **Deterministic Baseline Matcher (30% weight)**: Performs transparent lexical token normalization, skill alias resolution (e.g. `k8s` → `Kubernetes`, `drf` → `Django`), and required vs. preferred weighting.
- **LLM Semantic Matcher (70% weight)**: Analyzes contextual depth, transferrable domain experience, project outcomes, and extracts direct evidence quotes without hallucination or demographic bias.
- **Composite Scoring & Ranking**: Merges baseline and semantic evaluations into a final composite score `(0 - 100)` with deterministic tie-breaking and shortlist/review/reject recommendations.

---

## ⚡ Core Features

- **Multi-PDF Resume Ingestion**: Upload dozens of PDF resumes concurrently with size, magic-header, and multi-page validation.
- **Robust Text Extraction**: Powered by PyMuPDF (`fitz`), handling multi-page formatting and scanning warnings.
- **Structured Pydantic Models**: Transforms raw resume text into validated profiles (`CandidateProfile`, `JobProfile`, `SemanticEvaluation`).
- **Multi-Provider LLM Abstraction**: Supports Google Gemini, OpenAI, and a built-in intelligent **Offline Mock Provider** requiring zero API keys.
- **Anti-Bias Safeguards**: Explicitly excludes name, gender, age, race, religion, photograph, and personal characteristics from evaluation prompts.
- **Transparent Mathematical Audit**: Every candidate profile includes an explanation of the exact mathematical baseline calculation alongside AI justification.
- **Modern Interactive Dashboard**: React + Vite interface with drag-and-drop uploads, 1-click sample demo, leaderboard sorting, requirement evidence tags, and CSV export.
- **Full Database Persistence**: SQLAlchemy ORM storing candidates, resumes, parsed JSON, job postings, and historical match results.

---

## 🏗️ Architecture & Pipeline Flow

```text
       ┌────────────────────────┐
       │   Multiple Resume PDFs  │
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │   PyMuPDF Extraction   │
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐         ┌────────────────────────┐
       │   Structured Parsing   │         │    Job Description     │
       │   (CandidateProfile)   │         │      (JobProfile)      │
       └───────────┬────────────┘         └───────────┬────────────┘
                   │                                  │
                   ├─────────────────┬────────────────┤
                   │                 │                │
                   ▼                 ▼                ▼
         ┌───────────────────┐    ┌────────────────────────┐
         │ Baseline Matcher  │    │  LLM Semantic Matcher  │
         │ (Token / Aliases) │    │  (Context & Evidence)  │
         └─────────┬─────────┘    └───────────┬────────────┘
                   │                          │
                   │   Baseline Score (30%)   │ Semantic Score (70%)
                   │                          │
                   └───────────┬──────────────┘
                               │
                               ▼
                   ┌───────────────────────┐
                   │ Weighted Composite    │
                   │ Score & Ranker Engine │
                   └───────────┬───────────┘
                               │
                               ▼
                   ┌───────────────────────┐
                   │ SQLite DB Persistence │
                   └───────────┬───────────┘
                               │
                               ▼
                   ┌───────────────────────┐
                   │ React Dashboard & API │
                   └───────────────────────┘
```

---

## 📂 Project Structure

```text
resume screener/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app entry point & CORS
│   │   ├── core/
│   │   │   ├── config.py           # Pydantic BaseSettings & .env configuration
│   │   │   └── logging.py          # Centralized structured logger
│   │   ├── database/
│   │   │   ├── session.py          # SQLite / SQLAlchemy engine & session factory
│   │   │   └── models.py           # Candidate, Resume, JobDescription, MatchResult ORM
│   │   ├── schemas/
│   │   │   ├── resume.py           # CandidateProfile, ExperienceItem, EducationItem
│   │   │   ├── job.py              # JobProfile, JobCreateRequest, JobResponse
│   │   │   └── matching.py         # BaselineEvaluation, SemanticEvaluation, FinalMatchResult
│   │   ├── parsers/
│   │   │   ├── pdf_extractor.py    # PyMuPDF PDF parser & validation
│   │   │   ├── resume_parser.py    # LLM + Heuristic Structured Resume Parser
│   │   │   └── job_parser.py       # Job Description Analyzer & Extractor
│   │   ├── matching/
│   │   │   ├── baseline_matcher.py # Deterministic token/alias baseline matching engine
│   │   │   ├── semantic_matcher.py # LLM contextual semantic reasoning engine
│   │   │   ├── scorer.py           # Weighted composite scoring (30% Baseline + 70% Semantic)
│   │   │   └── ranker.py           # Candidate ranking & tie-breaker engine
│   │   ├── llm/
│   │   │   ├── base.py             # Abstract BaseLLMProvider interface
│   │   │   ├── mock_provider.py    # Offline intelligent mock LLM provider (0 API key)
│   │   │   ├── gemini_provider.py  # Google Gemini SDK provider
│   │   │   ├── openai_provider.py  # OpenAI SDK provider
│   │   │   └── factory.py          # Provider factory with automatic fallback
│   │   ├── services/
│   │   │   ├── screening_service.py # Orchestrator for end-to-end pipeline
│   │   │   └── candidate_service.py # Database query & retrieval service
│   │   └── api/
│   │       ├── routes_health.py    # Health check & active config
│   │       ├── routes_resume.py    # Resume text extraction & parsing
│   │       ├── routes_job.py       # Job parsing & CRUD
│   │       ├── routes_screen.py    # Multi-resume screening endpoint
│   │       └── routes_candidates.py# Candidate profile & historical result routes
│   │
│   ├── tests/
│   │   ├── conftest.py             # Pytest fixtures & isolated in-memory DB
│   │   ├── test_pdf_extractor.py   # PDF extraction unit tests
│   │   ├── test_parsers.py         # Structured parser unit tests
│   │   ├── test_baseline_matcher.py# Baseline alias and scoring tests
│   │   ├── test_semantic_matcher.py# Semantic LLM evaluation tests
│   │   ├── test_scorer_ranker.py   # Scorer & ranker tests
│   │   ├── test_database.py        # SQLAlchemy CRUD tests
│   │   ├── test_api.py             # FastAPI REST endpoint integration tests
│   │   └── verify_e2e.py           # Live end-to-end multi-resume test runner
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx          # Top brand, LLM status badge & demo button
│   │   │   ├── UploadSection.jsx   # Multi-file PDF drag-and-drop dropzone
│   │   │   ├── JobSection.jsx      # Job description textarea with quick presets
│   │   │   ├── ScreeningProgress.jsx # Real-time multi-stage screening animation
│   │   │   ├── RankingsDashboard.jsx # Executive Leaderboard table & KPI cards
│   │   │   └── CandidateDetailModal.jsx # Deep-dive audit modal with evidence tabs
│   │   ├── services/
│   │   │   └── api.js              # REST API client
│   │   ├── App.jsx                 # Root React application
│   │   └── index.css               # Modern dark slate styling tokens
│   ├── package.json
│   └── vite.config.js
│
├── samples/
│   ├── candidate_1_alex_chen_senior_backend.pdf
│   ├── candidate_2_sarah_johnson_fullstack.pdf
│   ├── candidate_3_david_kim_junior_dev.pdf
│   ├── candidate_4_emily_davis_frontend_specialist.pdf
│   ├── candidate_5_michael_patel_data_engineer.pdf
│   ├── sample_job_descriptions.json
│   └── generate_samples.py
│
├── docs/
│   └── demo.md                     # 2-3 minute executive demo script
├── .gitignore
└── README.md
```

---

## 🛠️ Technology Stack

| Layer | Technologies | Rationale |
| :--- | :--- | :--- |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2 | High performance, strict type validation, async endpoints, automatic OpenAPI docs |
| **Database** | SQLAlchemy 2.0, SQLite | Portable local development with clean migration readiness for PostgreSQL |
| **PDF Parser** | PyMuPDF (`fitz`), ReportLab | Ultra-fast C-extension based text extraction from multi-page PDFs |
| **LLM Engine** | Gemini 2.5 Flash, OpenAI GPT-4o-mini, Mock Provider | Clean provider abstraction with zero-configuration offline fallback |
| **Frontend** | React 18, Vite 6, Lucide React, CSS Variables | Lightning-fast modern dashboard with responsive glassmorphism UI |
| **Testing** | pytest, pytest-asyncio, httpx | 100% automated test suite with in-memory DB isolation |

---

## ⚙️ Environment Variables & Configuration

Configuration is managed via `.env` in `backend/`:

```env
# Application Settings
APP_ENV=development
DEBUG=true
PORT=8000
HOST=0.0.0.0

# CORS Allowed Origins
CORS_ORIGINS=http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173

# Database (Default: local SQLite database file)
DATABASE_URL=sqlite:///./resume_screener.db

# LLM Provider Configuration
# Options: "mock" (offline/zero-cost demo), "gemini", "openai"
LLM_PROVIDER=mock

# Google Gemini API Key (Required only if LLM_PROVIDER=gemini)
GEMINI_API_KEY=

# OpenAI API Key (Required only if LLM_PROVIDER=openai)
OPENAI_API_KEY=

# Gemini / OpenAI Model Names
GEMINI_MODEL=gemini-2.5-flash
OPENAI_MODEL=gpt-4o-mini

# Matching Engine Scoring Weights (Must sum to 1.0)
BASELINE_WEIGHT=0.30
SEMANTIC_WEIGHT=0.70

# Shortlist Decision Thresholds (0 - 100)
SHORTLIST_THRESHOLD=75.0
REVIEW_THRESHOLD=55.0

# File Upload Limits
MAX_UPLOAD_SIZE_MB=15
ALLOWED_EXTENSIONS=.pdf
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- **Python 3.10+** (Tested on Python 3.13)
- **Node.js v18+** and **npm**

### 2. Backend Setup
```bash
# Install Python dependencies
pip install -r backend/requirements.txt

# Generate realistic sample PDF resumes
python samples/generate_samples.py

# Start FastAPI backend server
python -m uvicorn backend.app.main:app --port 8000 --reload
```
*Backend runs on `http://127.0.0.1:8000` with Swagger Docs at `http://127.0.0.1:8000/docs`.*

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
*Frontend dashboard runs on `http://localhost:5173`.*

---

## 🧪 Testing Suite

Run the full automated pytest suite (23 unit & integration tests):

```bash
# Run backend test suite
pytest backend/tests -v
```

Run the live end-to-end verification against the running server:
```bash
python backend/tests/verify_e2e.py
```

---

## 📊 Scoring Methodology & Mathematical Formulation

### 1. Deterministic Baseline Score ($S_{base}$)
Evaluates exact tokens and alias mapping:
$$S_{base} = (W_{req} \times P_{req}) + (W_{pref} \times P_{pref}) + (W_{exp} \times E_{exp}) + (W_{edu} \times E_{edu})$$
- $P_{req}$: Percentage of required skills matched $(0 - 100\%)$
- $P_{pref}$: Percentage of preferred skills matched $(0 - 100\%)$
- Default Weights: $W_{req} = 0.70$, $W_{pref} = 0.20$, $W_{exp} = 0.05$, $W_{edu} = 0.05$

### 2. LLM Semantic Score ($S_{sem}$)
Context-aware evaluation of technical depth, transferrable domain experience, and evidence citations:
$$S_{sem} = (0.40 \times S_{skills}) + (0.35 \times S_{experience}) + (0.15 \times S_{education}) + (0.10 \times S_{projects})$$

### 3. Composite Final Score ($S_{final}$)
$$S_{final} = (\text{BASELINE\_WEIGHT} \times S_{base}) + (\text{SEMANTIC\_WEIGHT} \times S_{sem})$$
*(Default: $0.30 \times S_{base} + 0.70 \times S_{sem}$)*

### 4. Recommendation Decision Thresholds
- $S_{final} \ge 75.0 \implies$ **`SHORTLIST`** (Green badge)
- $55.0 \le S_{final} < 75.0 \implies$ **`REVIEW`** (Amber badge)
- $S_{final} < 55.0 \implies$ **`REJECT`** (Red badge)

---

## 🛡️ Security & Privacy

- **No Hardcoded Keys**: API credentials read strictly from `.env`.
- **Protected Characteristics Exclusion**: Candidate name, gender, age, race, nationality, religion, and photos are never evaluated.
- **Upload Validation**: File extension validation (`.pdf`), magic byte header check (`%PDF-`), and file size enforcement (`MAX_UPLOAD_SIZE_MB = 15`).
- **Database Safety**: Parameterized queries through SQLAlchemy ORM preventing SQL injection.

---

## 🔮 Limitations & Future Roadmap

- **OCR for Scanned PDFs**: Current extraction is layout-text based; integrating Tesseract OCR will add support for image-only scanned PDFs.
- **Batch Async Queuing**: For high-volume enterprise workloads (10,000+ resumes), asynchronous job processing using Celery / Redis workers can be introduced.
- **Customizable Weights UI**: Allow recruiters to adjust the 30/70 Baseline/Semantic weighting dynamically per job posting.

---

## 📄 License
This project is open-source under the MIT License.
