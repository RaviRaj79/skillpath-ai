from __future__ import annotations

import json
import os
import pickle
from functools import wraps
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "ai" / "models" / "skill_gap_model.pkl"

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
CORS(app)


def _is_development_mode() -> bool:
    return os.getenv("FLASK_ENV", "development").lower() == "development"


def _create_claude_client() -> anthropic.Anthropic | None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    return anthropic.Anthropic(api_key=api_key)


claude = _create_claude_client()

try:
    with MODEL_PATH.open("rb") as model_file:
        skill_model = pickle.load(model_file)
    print("Skill gap model loaded")
except FileNotFoundError:
    skill_model = None
    print("Skill gap model not found, using rule-based fallback")


def require_auth(handler):
    @wraps(handler)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token and not _is_development_mode():
            return jsonify({"error": "Unauthorized"}), 401
        return handler(*args, **kwargs)

    return decorated


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "mode": "development" if _is_development_mode() else "production",
            "llm_enabled": bool(claude),
            "ml_model_loaded": bool(skill_model),
        }
    )


@app.route("/api/skills/analyse", methods=["POST"])
@require_auth
def analyse_skills():
    data = request.get_json(silent=True) or {}
    github_username = data.get("github_username")
    quiz_answers = data.get("quiz_answers", {})
    target_role = data.get("target_role", "SDE-1")

    features = _extract_features(quiz_answers, github_username)

    if skill_model:
        gap_scores = skill_model.predict([features])[0]
        gap_map = _format_gap_map(gap_scores, target_role)
    else:
        gap_map = _rule_based_gap_analysis(quiz_answers, target_role)

    return jsonify(
        {
            "success": True,
            "gap_map": gap_map,
            "interview_readiness": _compute_readiness(gap_map),
            "roadmap": _generate_roadmap(gap_map),
            "top_gaps": sorted(gap_map, key=lambda item: item["gap"], reverse=True)[:3],
            "recommended_projects": _get_recommended_projects(gap_map),
        }
    )


@app.route("/api/copilot", methods=["POST"])
@require_auth
def career_copilot():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    student_profile = data.get("studentProfile", {})
    system_prompt = _build_mentor_system_prompt(student_profile)

    if not claude:
        return jsonify({"success": True, "reply": _demo_copilot_reply(messages, student_profile)})

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=system_prompt,
            messages=[{"role": item["role"], "content": item["content"]} for item in messages],
        )
        return jsonify({"success": True, "reply": response.content[0].text})
    except anthropic.APIError as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/projects/generate", methods=["POST"])
@require_auth
def generate_project():
    data = request.get_json(silent=True) or {}
    gap_skills = data.get("gap_skills", [])

    if not claude:
        project = _get_recommended_projects(
            [{"skill": gap_skills[0] if gap_skills else "System Design", "gap": 30}]
        )[0]
        project["description"] = "Demo fallback project generated without a live LLM key."
        return jsonify({"success": True, "project": project, "source": "fallback"})

    current_level = data.get("current_level", "intermediate")
    target_role = data.get("target_role", "SDE-1")
    tech_stack = data.get("tech_stack", ["Java", "Spring Boot", "PostgreSQL"])

    prompt = f"""You are a senior engineering lead at a top startup.
Generate a real, buildable mini-project spec for a student with these details:
- Target role: {target_role}
- Skill gaps to fix: {', '.join(gap_skills)}
- Current level: {current_level}
- Preferred tech: {', '.join(tech_stack)}

Output as JSON with keys:
- title
- description
- learning_goals
- tech_stack
- features
- evaluation_criteria
- estimated_days
- difficulty

Return only JSON."""

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        project = json.loads(response.content[0].text)
        project["id"] = f"proj_{hash(project['title']) % 100000}"
        return jsonify({"success": True, "project": project})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/projects/evaluate", methods=["POST"])
@require_auth
def evaluate_submission():
    data = request.get_json(silent=True) or {}
    github_url = data.get("github_url", "")
    criteria = data.get("evaluation_criteria", [])

    if not claude:
        breakdown = {criterion: 75 for criterion in criteria} or {"code_quality": 75}
        return jsonify(
            {
                "success": True,
                "evaluation": {
                    "overall_score": 75,
                    "breakdown": breakdown,
                    "strengths": [
                        "Project structure is clear enough for review",
                        "Submission includes a public repository URL",
                    ],
                    "improvements": [
                        "Add automated tests for the main flows",
                        "Document setup and architectural decisions in the README",
                    ],
                    "xp_earned": 300,
                    "passed": True,
                    "reviewed_repo": github_url,
                },
                "source": "fallback",
            }
        )

    prompt = f"""You are a senior code reviewer at a product startup.
Evaluate this GitHub submission: {github_url}
Criteria to check: {json.dumps(criteria)}

Return JSON with:
- overall_score
- breakdown
- strengths
- improvements
- xp_earned
- passed

Return only JSON."""

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        return jsonify({"success": True, "evaluation": json.loads(response.content[0].text)})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/employer/match", methods=["POST"])
@require_auth
def match_employers():
    data = request.get_json(silent=True) or {}
    student_skills = data.get("skills", {})

    employers = _get_mock_employer_pool()
    matches = []
    for employer in employers:
        fit_score = _compute_fit_score(student_skills, employer["required_skills"])
        if fit_score >= 50:
            matches.append(
                {
                    **employer,
                    "fit_score": fit_score,
                    "gap_skills": _compute_missing(student_skills, employer["required_skills"]),
                }
            )

    matches.sort(key=lambda item: item["fit_score"], reverse=True)
    return jsonify({"success": True, "matches": matches[:10]})


@app.route("/api/portfolio/generate", methods=["POST"])
@require_auth
def generate_portfolio():
    data = request.get_json(silent=True) or {}
    student = data.get("student", {})
    projects = data.get("projects", [])
    target_role = data.get("target_role", "SDE-1")

    if not claude:
        username = student.get("username", "demo")
        return jsonify(
            {
                "success": True,
                "resume": {
                    "summary": f"Aspiring {target_role} candidate with hands-on project work and a structured upskilling plan.",
                    "experience_bullets": [
                        "Built portfolio projects aligned to backend interview expectations.",
                        "Documented implementation details and trade-offs clearly.",
                        "Practised project delivery against a 14-day roadmap.",
                        "Improved readiness through repeated feedback loops.",
                    ],
                    "skills_section": [
                        "Python",
                        "Flask",
                        "REST APIs",
                        "SQL",
                        "Testing",
                        "Git",
                    ],
                    "keywords": ["backend", "api", "sql", "testing", "python", "flask"],
                    "linkedin_headline": f"{target_role} candidate building production-style projects",
                },
                "portfolio_url": f"https://skillpath.ai/p/{username}",
                "source": "fallback",
            }
        )

    prompt = f"""You are a professional resume writer specialising in tech placements.
Create ATS-optimised resume bullets for:
Student: {json.dumps(student)}
Projects completed: {json.dumps([project.get('title', '') for project in projects])}
Target role: {target_role}

Return JSON with:
- summary
- experience_bullets
- skills_section
- keywords
- linkedin_headline

Return only JSON."""

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=700,
            messages=[{"role": "user", "content": prompt}],
        )
        username = student.get("username", "demo")
        return jsonify(
            {
                "success": True,
                "resume": json.loads(response.content[0].text),
                "portfolio_url": f"https://skillpath.ai/p/{username}",
            }
        )
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


def _build_mentor_system_prompt(profile: dict) -> str:
    name = profile.get("name", "the student")
    gaps = profile.get("gaps", ["DSA", "System Design"])
    readiness = profile.get("successRate", 38)
    target = profile.get("targetRole", "SDE-1")
    return f"""You are SkillPath AI's Career Copilot, a senior engineer mentor.

Student profile:
- Name: {name}
- Target role: {target}
- Current interview readiness: {readiness}%
- Critical skill gaps: {', '.join(gaps)}

Be concise, technical, warm, and always end with one concrete next action.
Never repeat gap analysis unless asked. Focus on actionable advice.
Use markdown formatting sparingly. Max 150 words per response."""


def _demo_copilot_reply(messages: list[dict], profile: dict) -> str:
    latest_message = next((item["content"] for item in reversed(messages) if item["role"] == "user"), "")
    focus_gap = ", ".join(profile.get("gaps", ["System Design", "SQL"]))
    return (
        f"You asked about: {latest_message or 'your next step'}.\n\n"
        f"Your current focus should be {focus_gap}. Break the problem into one interview-sized drill today, "
        "then turn that drill into a small portfolio artifact.\n\n"
        "**Next step:** spend 45 minutes solving one gap-specific exercise and write down the trade-offs you used."
    )


def _extract_features(quiz_answers: dict, github_username: str | None) -> list[int]:
    skill_keys = [
        ("quiz_dsa", "dsa"),
        ("quiz_sql", "sql"),
        ("quiz_system_design", "system_design"),
        ("quiz_api_design", "api"),
        ("quiz_testing", "testing"),
        ("quiz_devops", "docker"),
        ("quiz_git", "git"),
        ("quiz_os_concepts", "os_concepts"),
    ]
    features = [int(quiz_answers.get(primary, quiz_answers.get(legacy, 0))) for primary, legacy in skill_keys]

    github_signals = [
        5 if github_username else 0,
        20 if github_username else 0,
        2 if github_username else 0,
        1 if github_username else 0,
        0,
        0,
    ]
    return features + github_signals


def _format_gap_map(gap_scores, target_role: str) -> list[dict]:
    skill_names = [
        "DSA",
        "SQL & Databases",
        "System Design",
        "API Design",
        "Testing",
        "DevOps",
        "Git/CI-CD",
        "OS Concepts",
    ]
    thresholds = {"SDE-1": [80, 75, 65, 80, 70, 55, 80, 60]}
    reqs = thresholds.get(target_role, thresholds["SDE-1"])
    return [
        {
            "skill": name,
            "current": int(score * 100),
            "required": required,
            "gap": max(0, required - int(score * 100)),
        }
        for name, score, required in zip(skill_names, gap_scores, reqs)
    ]


def _rule_based_gap_analysis(answers: dict, target_role: str) -> list[dict]:
    del target_role
    defaults = {
        "DSA": int(answers.get("quiz_dsa", answers.get("dsa", 55))),
        "SQL & Databases": int(answers.get("quiz_sql", answers.get("sql", 40))),
        "System Design": int(answers.get("quiz_system_design", answers.get("system_design", 20))),
        "API Design": int(answers.get("quiz_api_design", answers.get("api", 75))),
        "Testing": int(answers.get("quiz_testing", answers.get("testing", 45))),
        "DevOps": int(answers.get("quiz_devops", answers.get("docker", 25))),
        "Git/CI-CD": int(answers.get("quiz_git", answers.get("git", 70))),
        "OS Concepts": int(answers.get("quiz_os_concepts", answers.get("os_concepts", 50))),
    }
    requirements = {
        "DSA": 80,
        "SQL & Databases": 75,
        "System Design": 65,
        "API Design": 80,
        "Testing": 70,
        "DevOps": 55,
        "Git/CI-CD": 80,
        "OS Concepts": 60,
    }
    return [
        {
            "skill": skill,
            "current": current,
            "required": requirements[skill],
            "gap": max(0, requirements[skill] - current),
        }
        for skill, current in defaults.items()
    ]


def _compute_readiness(gap_map: list[dict]) -> int:
    if not gap_map:
        return 0
    score = sum(min(item["current"] / item["required"], 1.0) for item in gap_map) / len(gap_map)
    return round(score * 100)


def _generate_roadmap(gap_map: list[dict]) -> dict:
    top_gaps = sorted(gap_map, key=lambda item: item["gap"], reverse=True)[:3]
    return {
        "days_1_5": f"Focus on {top_gaps[0]['skill'] if top_gaps else 'DSA'} and complete Project 1.",
        "days_6_10": f"Focus on {top_gaps[1]['skill'] if len(top_gaps) > 1 else 'System Design'} and complete Project 2.",
        "days_11_14": "Finalize portfolio, practise mock interviews, and review employer matches.",
    }


def _get_recommended_projects(gap_map: list[dict]) -> list[dict]:
    top_gap = sorted(gap_map, key=lambda item: item["gap"], reverse=True)[0]["skill"] if gap_map else "System Design"
    project_map = {
        "System Design": {"title": "Distributed URL Shortener", "difficulty": "Intermediate", "days": 5},
        "SQL & Databases": {"title": "Real-time Analytics Dashboard", "difficulty": "Intermediate", "days": 4},
        "DSA": {"title": "LRU Cache API", "difficulty": "Intermediate", "days": 3},
        "Testing": {"title": "E-commerce API Test Suite", "difficulty": "Beginner", "days": 3},
    }
    fallback = project_map["System Design"]
    return [project_map.get(top_gap, fallback)]


def _get_mock_employer_pool() -> list[dict]:
    return [
        {
            "company": "Razorpay",
            "role": "SDE-1",
            "package": "INR 18-22 LPA",
            "required_skills": {"dsa": 80, "sql": 70, "api": 85, "system_design": 60},
        },
        {
            "company": "Zepto",
            "role": "SDE-1",
            "package": "INR 16-20 LPA",
            "required_skills": {"dsa": 75, "sql": 75, "api": 80, "system_design": 55},
        },
        {
            "company": "CRED",
            "role": "SDE-1",
            "package": "INR 20-25 LPA",
            "required_skills": {"dsa": 85, "sql": 65, "api": 85, "system_design": 70},
        },
        {
            "company": "Groww",
            "role": "SDE-1",
            "package": "INR 15-18 LPA",
            "required_skills": {"dsa": 70, "sql": 80, "api": 75, "system_design": 55},
        },
    ]


def _compute_fit_score(student_skills: dict, required_skills: dict) -> int:
    if not required_skills:
        return 0
    total = sum(min(student_skills.get(key, 0) / value, 1.0) for key, value in required_skills.items())
    return round(total / len(required_skills) * 100)


def _compute_missing(student_skills: dict, required_skills: dict) -> list[str]:
    return [key for key, value in required_skills.items() if student_skills.get(key, 0) < value]


if __name__ == "__main__":
    app.run(debug=True, port=5000)
