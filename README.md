# CareerVibe AI 3.0 — Product Edition

CareerVibe AI is a portfolio-grade CV ↔ job matching application built with
Python, Streamlit, scikit-learn, SQLite, Plotly and PyPDF.

It is designed as a real software project rather than a single notebook demo.

## Core features

- PDF / TXT CV upload
- Job description analysis
- TF-IDF + Cosine Similarity
- Technical skill extraction
- Missing skill detection
- ATS-style keyword coverage
- Explainable hybrid match score
- Prioritized CV improvement actions
- Multi-job comparison
- SQLite analysis history
- Analytics dashboard
- TXT and HTML report export
- Local-first privacy model
- Automated tests
- Docker support
- Modular application architecture

## Architecture

```text
CareerVibe_AI_Production/
├── streamlit_app.py
├── app/
│   ├── main.py
│   ├── components/
│   │   ├── charts.py
│   │   └── ui.py
│   └── pages/
│       ├── analyze.py
│       ├── compare.py
│       ├── dashboard.py
│       └── about.py
├── src/
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── logging.py
│   ├── domain/
│   │   └── models.py
│   ├── repositories/
│   │   └── analysis_repository.py
│   └── services/
│       ├── analysis_service.py
│       ├── report_service.py
│       ├── skills_catalog.py
│       └── text_service.py
├── scripts/
│   └── init_db.py
├── tests/
│   ├── test_analysis.py
│   └── test_text_service.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

## Run locally

Python 3.10+ is recommended.

### 1. Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run tests

```bash
pytest -q
```

### 4. Start the app

```bash
streamlit run streamlit_app.py
```

## Run with Docker

```bash
docker compose up --build
```

Then open `http://localhost:8501`.

## Scoring model

The overall score combines three explainable signals:

- 42% TF-IDF / Cosine Similarity
- 43% technical skill coverage
- 15% ATS-style keyword coverage

The weights are intentionally transparent and can later be calibrated with
labeled CV–job pairs.

## Privacy and responsible AI

CareerVibe AI processes uploaded CV text locally and does not transmit CV
content to an external model API.

The scoring pipeline does not use age, gender, photo, ethnicity, religion or
other protected attributes. It is intended as a CV tailoring and career
decision-support tool, not an automated hiring decision system.

## Suggested portfolio description

**CareerVibe AI — Explainable CV & Job Matching Platform**

Developed a modular NLP application that compares CVs against job descriptions
using TF-IDF, Cosine Similarity, skill extraction and ATS keyword analysis.
Implemented SQLite persistence, multi-role comparison, analytics dashboards,
downloadable reports, automated tests and Docker deployment.


## V3 additions

- Native Turkish product interface
- Real 5 MB Streamlit upload limit
- CV Intelligence section parsing
- Evidence / impact score
- Strengths & risk analysis
- Smart Career Coach actions
- Radar profile visualization
- Richer multi-job ranking
- Expanded analytics dashboard
- 5-dimension downloadable reports


## V5 — Career Coach Edition

- Added a dedicated **AI Kariyer Koçu** workspace.
- Coach automatically uses the latest CV/job analysis as context.
- Added conversational chat history, quick questions and contextual answers.
- Added direct **Bu Analizi AI Koçla Konuş** handoff from analysis results.
- Coach covers application decisions, CV/ATS improvements, skill gaps, interview preparation and learning plans.
- Privacy-first architecture: the coach runs locally on explainable analysis signals; CV content is not sent to an external LLM.
- Main product navigation is now Analyze / Compare / AI Career Coach / Dashboard; About remains secondary.
