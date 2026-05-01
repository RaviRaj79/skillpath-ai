# SkillPath AI - Round 2 Submission

## What This Prototype Demonstrates

SkillPath AI is a working prototype of an AI-driven career acceleration platform for engineering students. This submission demonstrates:

- student onboarding and skill intake
- AI-style skill gap analysis with a 14-day roadmap
- career copilot chat experience
- employer-side candidate intelligence dashboard

The current prototype is a demo-focused implementation intended to showcase the core user journey and product thinking for Round 2.

## Live Demo Scope

Implemented and runnable in this repository:

- Flask backend API
- Next.js frontend demo shell
- onboarding experience
- skill analysis endpoint and fallback scoring
- copilot experience with demo fallback responses
- employer dashboard UI

Not fully productionized in this submission:

- real authentication flow
- hosted deployment
- full database-backed persistence
- real employer integrations
- production ML artifact and live external AI workflows

## How To Run

### Backend

```powershell
cd r:\SkillPath_AI_GitHub_Package\skillpath-ai
pip install -r requirements.txt
python backend\app.py
```

### Frontend

```powershell
cd r:\SkillPath_AI_GitHub_Package\skillpath-ai\frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:3000`

## Demo Pages

- `/`
- `/onboarding`
- `/dashboard`
- `/copilot`
- `/employer`

## Suggested Judge Demo Flow

1. Open `/onboarding`
2. Complete the intake quiz to show skill-gap detection
3. Open `/dashboard` to show the heatmap and roadmap concept
4. Open `/copilot` to show mentor interaction
5. Open `/employer` to show recruiter-side value

## Repository Notes

- The backend is designed to run in development mode without API keys.
- If no `ANTHROPIC_API_KEY` is provided, copilot-style endpoints return safe demo fallback responses.
- If the ML model file is missing, the backend falls back to rule-based skill scoring so the prototype still works.
