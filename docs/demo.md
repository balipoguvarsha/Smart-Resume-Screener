# 🎬 2-to-3 Minute Executive Demonstration Guide

This guide provides a structured, click-by-click demonstration flow for showcasing the **Smart Resume Screener** to hiring teams, executives, and technical evaluators.

---

## ⏱️ Demonstration Timeline (Total: 2–3 Minutes)

```text
[0:00 - 0:30]  → System Overview, Architecture, & LLM Mode
[0:30 - 1:00]  → Inputting Resumes & Job Requirements (1-Click Demo)
[1:00 - 1:30]  → Multi-Stage Screening Pipeline Execution
[1:30 - 2:15]  → Executive Leaderboard & Baseline vs. Semantic Comparison
[2:15 - 3:00]  → Candidate Deep-Dive Modal (Evidence, Gaps, AI Justification)
```

---

## Step 1: Open the Application & Explain Architecture (0:00 – 0:30)

1. Open your web browser to **`http://localhost:5173`** (or `http://127.0.0.1:5173`).
2. Point out the top navigation bar:
   - **Active LLM Provider Badge**: Displays whether the system is running in **Mock Mode** (zero-cost, offline deterministic demo) or live **Google Gemini / OpenAI Mode**.
   - **Backend Status Indicator**: Live connectivity to the FastAPI REST backend (`http://127.0.0.1:8000`).
   - **1-Click Sample Demo Button**: Fast test harness with pre-loaded realistic candidate PDF resumes.
3. State the core value proposition:
   > *"Traditional resume screeners are either simplistic keyword searchers or unpredictable LLM wrappers. This system combines **deterministic rule-based baseline matching (30%)** with **context-aware LLM semantic intelligence (70%)** to produce auditable, unbiased, and mathematically grounded candidate rankings."*

---

## Step 2: Upload Resumes & Job Description (0:30 – 1:00)

1. Click the **"1-Click Sample Demo"** button in the header (or drag-and-drop sample PDFs from `samples/` into the upload dropzone).
2. Point out the 5 diverse candidate profiles:
   - **Alex Chen**: Senior Backend Engineer (FastAPI, PostgreSQL, Redis, Docker, AWS, 6 years exp).
   - **Sarah Johnson**: Full Stack Developer (React, TypeScript, Python, SQL, 4 years exp).
   - **David Kim**: Junior Developer (Python, Django, SQLite, 1.5 years exp).
   - **Emily Davis**: Frontend Specialist (React, Next.js, CSS, Figma — minimal backend).
   - **Michael Patel**: Data & ML Engineer (Python, SQL, PostgreSQL, PyTorch, FastAPI).
3. Review the **Job Description** section:
   - The preset *Senior Python Backend Engineer* is loaded, detailing must-have skills, preferred tools, and responsibilities.

---

## Step 3: Launch Screening Pipeline (1:00 – 1:30)

1. Click **"Start Smart Screening (5 Resumes)"**.
2. Walk the audience through the real-time stage progression:
   1. `PyMuPDF` extracting multi-page clean text from raw PDF streams.
   2. LLM + Pydantic structuring candidate profiles (skills, experience, education, projects).
   3. Job Description parsing (separating required vs. preferred criteria).
   4. Deterministic Baseline Matcher resolving skill aliases (e.g. `k8s` → `Kubernetes`, `postgres` → `PostgreSQL`).
   5. LLM Semantic Engine analyzing transferrable experience, depth, and evidence citations.
   6. Composite scoring formula calculating final weighted scores.
   7. Storing records in SQLite database and sorting leaderboard ranks.

---

## Step 4: Review Executive Leaderboard & Metrics (1:30 – 2:15)

1. Highlight the **Executive Summary KPI Cards**:
   - **Total Screened**: 5
   - **Shortlisted**: 1 (Alex Chen)
   - **Rejected / Review**: 4
   - **Top Score**: 93.7 / 100
2. Show the **Leaderboard Table**:
   - **Rank #1: Alex Chen** (`93.7/100` Final Score) → Baseline: `97.8`, Semantic: `91.9` (`SHORTLIST`)
   - **Rank #2: Michael Patel** (`53.4/100` Final Score)
   - **Rank #3: Sarah Johnson** (`49.4/100` Final Score)
   - **Rank #4: David Kim** (`45.5/100` Final Score)
   - **Rank #5: Emily Davis** (`23.9/100` Final Score) → Baseline: `7.5`, Semantic: `31.0` (`REJECT`)
3. Explain the **Baseline vs. Semantic difference**:
   > *"Notice how the deterministic baseline immediately penalizes candidates missing required keywords (Emily Davis received a baseline of 7.5), while the semantic engine evaluates qualitative depth and provides context-specific evidence."*

---

## Step 5: Candidate Deep-Dive Audit & Evidence (2:15 – 3:00)

1. Click the **"Inspect"** button on **Alex Chen** (Rank #1):
   - **Evaluation Overview Tab**:
     - Final composite score formula breakdown: `(0.30 × 97.8) + (0.70 × 91.9) = 93.7`.
     - Sub-scores for Skills (98/100), Experience (96/100), Education (92/100), Projects (95/100).
     - AI Justification explaining why candidate is recommended for Shortlist.
     - Key Strengths list.
   - **Matched vs. Missing Tab**:
     - Direct quotes from the candidate's resume citing evidence for each satisfied requirement.
     - Unfulfilled criteria with impact ratings.
   - **Parsed Resume Tab**:
     - Clean structured view of normalized skills, work timeline, and education.
   - **Extracted Raw Text Tab**:
     - View raw PDF text stream for complete verification and compliance auditability.
2. Click **Export CSV Report** to demonstrate HR integration capabilities.

---

## Key Talking Points for Evaluators

| Question / Topic | Answer |
| :--- | :--- |
| **Is this just an LLM wrapper?** | No. A separate deterministic baseline matching engine with token normalization and alias resolution operates independently before LLM semantic matching. |
| **How is candidate bias prevented?** | Candidate personal characteristics (name, gender, age, photo, religion, race, nationality) are strictly excluded from scoring prompts. |
| **What happens if LLM API goes down?** | Automatic resilient fallback to heuristic parsing and local scoring without application crash. |
| **Can we switch to PostgreSQL or OpenAI?** | Yes. Built with SQLAlchemy (ORM ready for PostgreSQL) and an LLM provider abstraction supporting Gemini, OpenAI, or Mock with environment variables. |
