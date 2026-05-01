# Architecture

SkillPath AI currently ships as a lightweight demo stack:

- `backend/app.py`: Flask API with local-development fallbacks for missing model and API keys.
- `frontend/`: Next.js app shell that renders the original onboarding, copilot, and dashboard demos.
- `ai/`: standalone agent and training scripts.
- `docker-compose.yml`: local infrastructure for Postgres, Redis, Neo4j, n8n, and the Flask backend.

The backend is intentionally self-contained so the demo still runs without external services. When API keys are missing, LLM-backed endpoints return deterministic fallback responses instead of failing.
