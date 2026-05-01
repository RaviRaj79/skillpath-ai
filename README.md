# SkillPath AI

SkillPath AI is a demo career acceleration platform with:

- a Flask backend for skill analysis, mentor chat, project generation, and employer matching
- a Next.js frontend shell for the onboarding flow and demo dashboards
- AI helper scripts under `ai/`
- optional local infrastructure via Docker Compose

For hackathon submission context, see [SUBMISSION.md](./SUBMISSION.md).

## Repository Layout

```text
skillpath-ai/
|-- backend/
|   |-- app.py
|   `-- Dockerfile
|-- frontend/
|   |-- package.json
|   |-- next.config.js
|   `-- src/
|       |-- components/
|       |-- lib/
|       |-- pages/
|       `-- styles/
|-- ai/
|   |-- agents/
|   |-- models/
|   `-- prompts/
|-- api/
|   `-- skillpath_openapi.yaml
|-- docs/
|   |-- API_REFERENCE.md
|   |-- ARCHITECTURE.md
|   |-- CONTRIBUTING.md
|   |-- DEMO_FLOW.md
|   `-- schema.sql
|-- docker-compose.yml
|-- requirements.txt
`-- .env.example
```

## Run Locally

### Backend

```powershell
cd r:\SkillPath_AI_GitHub_Package\skillpath-ai
pip install -r requirements.txt
python backend\app.py
```

The backend listens on `http://localhost:5000`.

Notes:

- In local development, auth is bypassed automatically.
- If `ANTHROPIC_API_KEY` is missing, LLM routes return demo fallback responses.
- If `ai/models/skill_gap_model.pkl` is missing, the API falls back to rule-based scoring.
- If you want the optional training and data stack too, install `pip install -r requirements-ai.txt`.

### Frontend

```powershell
cd r:\SkillPath_AI_GitHub_Package\skillpath-ai\frontend
npm install
npm run dev
```

The frontend listens on `http://localhost:3000`.

Available pages:

- `/`
- `/onboarding`
- `/dashboard`
- `/copilot`
- `/employer`

## Prototype Scope

This repository contains a working prototype for demo and evaluation purposes. It currently focuses on the core flow:

- onboarding and skill intake
- skill gap analysis
- copilot experience
- employer dashboard demo

Some platform elements shown in the pitch are roadmap-level ideas and are not fully productionized in this codebase yet.

## Docker Compose

```powershell
cd r:\SkillPath_AI_GitHub_Package\skillpath-ai
docker-compose up --build
```

This starts:

- Postgres on `5432`
- Redis on `6379`
- Neo4j on `7474` and `7687`
- n8n on `5678`
- Flask backend on `5000`

## Environment

Copy the sample file if you want to provide real keys:

```powershell
Copy-Item .env.example .env
```

Then fill in any keys you want to use. The demo still runs without most of them.
