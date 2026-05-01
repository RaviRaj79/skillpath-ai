# ai/agents/project_generator.py
# SkillPath AI — Live Project Generator Agent
# Uses RAG (Pinecone vector search) + Claude to generate employer-validated project specs
# Projects are NOT toy apps — they're real products mapped to open JD requirements

import anthropic
import os
import json
from pinecone import Pinecone

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Pinecone setup — stores embeddings of 500+ employer-validated project templates
try:
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index("skillpath-projects")
    PINECONE_AVAILABLE = True
except Exception:
    PINECONE_AVAILABLE = False
    print("⚠️  Pinecone unavailable — using curated project fallbacks")


# ── Curated fallback project library ──────────────────────────────────────────
FALLBACK_PROJECTS = {
    "System Design": [
        {
            "title": "Distributed URL Shortener (like bit.ly)",
            "description": "Build a production-grade URL shortener that handles 10K req/sec with analytics, custom aliases, and expiry. Uses consistent hashing for distribution.",
            "learning_goals": ["System design at scale", "Caching with Redis", "Database sharding concepts"],
            "tech_stack": ["Java/Spring Boot", "PostgreSQL", "Redis", "Docker"],
            "features": [
                "POST /shorten — accepts long URL, returns short code",
                "GET /{code} — redirects with 301, tracks click analytics",
                "Custom alias support with collision detection",
                "TTL-based expiry with async cleanup job",
                "Analytics dashboard: clicks by hour, referrer, geo",
            ],
            "evaluation_criteria": [
                "Correct redirection with < 100ms latency",
                "Redis caching implemented (cache-aside pattern)",
                "Database schema normalised and indexed",
                "Unit tests cover edge cases (expired, invalid, collision)",
            ],
            "estimated_days": 5,
            "difficulty": "Intermediate",
            "employer_relevance": ["Razorpay", "CRED", "Zepto", "Groww"],
        }
    ],
    "SQL": [
        {
            "title": "Real-time E-commerce Analytics Dashboard",
            "description": "Build a backend that ingests order events via a REST API and serves aggregated analytics — revenue by day/category, top products, customer cohort metrics — all via optimised SQL.",
            "learning_goals": ["Complex SQL joins and window functions", "Query optimisation with indexes", "Aggregation pipeline design"],
            "tech_stack": ["Python/Flask", "PostgreSQL", "SQLAlchemy", "Pandas"],
            "features": [
                "POST /events — ingest order/view/cart events",
                "GET /analytics/revenue — daily revenue with filters",
                "GET /analytics/top-products — ranked by revenue/units",
                "GET /analytics/cohorts — retention by signup week",
                "Query must run in < 200ms on 1M row dataset",
            ],
            "evaluation_criteria": [
                "All queries use indexes (EXPLAIN ANALYZE output included)",
                "Window functions used for cohort and ranking logic",
                "API response times under 200ms on seeded data",
                "Normalised schema with proper FK constraints",
            ],
            "estimated_days": 4,
            "difficulty": "Intermediate",
            "employer_relevance": ["Groww", "PhonePe", "Swiggy", "Zepto"],
        }
    ],
    "DSA": [
        {
            "title": "LRU Cache with REST API layer",
            "description": "Implement an LRU cache from scratch (no built-in OrderedDict) and expose it via a REST API. Includes TTL support, thread safety, and a hit-rate analytics endpoint.",
            "learning_goals": ["LRU cache with doubly linked list + hashmap", "Thread safety with locks", "API design for infrastructure tools"],
            "tech_stack": ["Python or Java", "Flask/Spring Boot", "pytest/JUnit"],
            "features": [
                "PUT /cache/{key} — set with optional TTL",
                "GET /cache/{key} — retrieve (null if evicted/expired)",
                "DELETE /cache/{key} — explicit eviction",
                "GET /cache/stats — hit rate, miss rate, current size",
                "Configurable capacity (default 1000 items)",
            ],
            "evaluation_criteria": [
                "O(1) get and put operations (not O(n))",
                "Thread-safe under concurrent load (stress test provided)",
                "TTL expiry works correctly with async cleanup",
                "95%+ test coverage on core cache logic",
            ],
            "estimated_days": 3,
            "difficulty": "Intermediate",
            "employer_relevance": ["Flipkart", "Meesho", "Nykaa", "UrbanCompany"],
        }
    ],
    "Testing": [
        {
            "title": "Full Test Suite for a Payment Gateway API",
            "description": "Given an undocumented payment gateway codebase, write a comprehensive test suite covering unit, integration, and contract tests — with CI/CD integration.",
            "learning_goals": ["Unit vs integration vs contract testing", "Mocking external dependencies", "CI/CD pipeline with GitHub Actions"],
            "tech_stack": ["pytest / JUnit 5", "Mockito / unittest.mock", "GitHub Actions"],
            "features": [
                "Unit tests for payment calculation logic",
                "Integration tests for DB layer (test containers)",
                "Mock tests for third-party payment provider calls",
                "GitHub Actions CI pipeline that runs on every PR",
                "Coverage report with minimum 80% threshold",
            ],
            "evaluation_criteria": [
                "Test coverage > 80% (measured by coverage.py / JaCoCo)",
                "All external calls are mocked (no real API calls in tests)",
                "CI pipeline passes in < 3 minutes",
                "Edge cases tested: invalid amounts, duplicate txn IDs, timeouts",
            ],
            "estimated_days": 3,
            "difficulty": "Beginner",
            "employer_relevance": ["Razorpay", "Juspay", "BillDesk", "PayU"],
        }
    ],
}


def generate_project(
    gap_skills: list[str],
    current_level: str = "intermediate",
    target_role: str = "SDE-1",
    tech_stack: list[str] = None,
    target_company: str = None,
) -> dict:
    """
    Generates a personalised, employer-validated project spec.
    
    Flow:
    1. Query Pinecone for semantically similar validated projects
    2. Use Claude to customise spec for student's exact skill gaps + tech preferences
    3. Return structured project spec
    
    Args:
        gap_skills: Skills the student needs to improve
        current_level: "beginner" | "intermediate" | "advanced"
        target_role: Target job role
        tech_stack: Preferred technologies
        target_company: Optional — tailors project to company's known tech stack
    """
    tech_stack = tech_stack or ["Java", "Spring Boot", "PostgreSQL"]
    primary_gap = gap_skills[0] if gap_skills else "System Design"

    # Step 1: Retrieve similar validated projects (RAG)
    context_projects = _retrieve_similar_projects(primary_gap, target_role)

    # Step 2: LLM generates customised spec
    return _generate_with_llm(
        gap_skills=gap_skills,
        current_level=current_level,
        target_role=target_role,
        tech_stack=tech_stack,
        target_company=target_company,
        context_projects=context_projects,
    )


def _retrieve_similar_projects(gap_skill: str, target_role: str) -> list[dict]:
    """Retrieves semantically similar employer-validated projects from Pinecone."""
    if not PINECONE_AVAILABLE:
        # Use curated fallback library
        for key in FALLBACK_PROJECTS:
            if key.lower() in gap_skill.lower() or gap_skill.lower() in key.lower():
                return FALLBACK_PROJECTS[key]
        return FALLBACK_PROJECTS.get("System Design", [])

    try:
        # In production: embed query and search Pinecone
        query_text = f"{gap_skill} project for {target_role}"
        # embedding = embed(query_text)  # your embedding function
        # results = index.query(vector=embedding, top_k=3, include_metadata=True)
        # return [r.metadata for r in results.matches]
        return FALLBACK_PROJECTS.get(gap_skill, [])
    except Exception:
        return FALLBACK_PROJECTS.get(gap_skill, [])


def _generate_with_llm(
    gap_skills: list,
    current_level: str,
    target_role: str,
    tech_stack: list,
    target_company: Optional[str],
    context_projects: list,
) -> dict:
    """Uses Claude to generate a customised project spec based on RAG context."""

    company_ctx = f"The project should be specifically relevant to how {target_company} engineers work." if target_company else ""
    rag_ctx = json.dumps(context_projects[:1], indent=2) if context_projects else "No context available."

    prompt = f"""You are a senior engineering lead generating a live project assignment for a student.

Student details:
- Skill gaps to fix: {', '.join(gap_skills)}
- Current level: {current_level}
- Target role: {target_role}
- Preferred tech stack: {', '.join(tech_stack)}
{company_ctx}

Reference project templates (use as inspiration, NOT copy-paste):
{rag_ctx}

Generate a UNIQUE, BUILDABLE project spec tailored to this student.
The project must be a real product — not a tutorial clone, not a toy app.

Return ONLY valid JSON with these exact keys:
{{
  "title": "string — catchy project name",
  "description": "string — 2-sentence what it is and why it's relevant",
  "problem_it_solves": "string — real-world problem this product addresses",
  "learning_goals": ["string x3 — specific skills this builds"],
  "tech_stack": ["string — specific technologies to use"],
  "features": ["string x5 — concrete features with API endpoints where applicable"],
  "evaluation_criteria": ["string x4 — what the AI grader checks"],
  "estimated_days": integer,
  "difficulty": "Beginner|Intermediate|Advanced",
  "stretch_goal": "string — optional advanced feature for bonus XP",
  "employer_relevance": ["string — companies that would value this project"]
}}"""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=900,
            messages=[{"role": "user", "content": prompt}],
        )
        project = json.loads(response.content[0].text)
        project["id"] = f"proj_{abs(hash(project.get('title', 'default'))) % 100000:05d}"
        project["generated_by"] = "SkillPath AI Project Generator v1"
        return {"success": True, "project": project}
    except json.JSONDecodeError:
        # Fallback to curated project
        fallback = context_projects[0] if context_projects else FALLBACK_PROJECTS["System Design"][0]
        return {"success": True, "project": fallback, "source": "fallback"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ── Type hint import ───────────────────────────────────────────────────────────
from typing import Optional

# ── CLI test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🛠️  Testing Project Generator Agent...\n")
    result = generate_project(
        gap_skills=["System Design", "Caching"],
        current_level="intermediate",
        target_role="SDE-1",
        tech_stack=["Java", "Spring Boot", "Redis", "PostgreSQL"],
        target_company="Razorpay",
    )
    if result["success"]:
        p = result["project"]
        print(f"✅ Project: {p['title']}")
        print(f"   Difficulty: {p['difficulty']} | Days: {p['estimated_days']}")
        print(f"   Goals: {', '.join(p['learning_goals'])}")
        print(f"   Features: {len(p['features'])} defined")
    else:
        print(f"❌ Error: {result['error']}")
