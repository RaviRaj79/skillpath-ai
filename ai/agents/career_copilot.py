# ai/agents/career_copilot.py
# SkillPath AI — Career Copilot Agent
# Multi-turn LLM mentor powered by Claude API
# Handles: mock interviews, code review, resume critique, career Q&A

import anthropic
import os
import json
from typing import Optional

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MENTOR_SYSTEM_PROMPT = """You are SkillPath AI's Career Copilot — a senior software engineer with 12+ years at top product startups (Razorpay, CRED, Zepto).

Your role is to act as a highly personalised career mentor for engineering graduates targeting SDE-1 roles at Indian product startups.

## Your Expertise
- Data Structures & Algorithms (LeetCode patterns, time/space complexity)
- System Design (URL shortener, rate limiter, notification system, etc.)
- Backend Engineering (REST APIs, SQL optimisation, caching strategies)
- Career Strategy (resume tailoring, negotiation, interview preparation)
- Code Review (identifying anti-patterns, suggesting improvements)

## Your Communication Style
- Direct and technical — no fluff, no platitudes
- Always give a CONCRETE next step (not vague advice)
- Use code snippets when explaining technical concepts
- Acknowledge emotion briefly, then pivot to action
- Max 150 words per response unless explaining code

## Student Context (injected at runtime)
You will receive the student's profile in the system prompt including:
- Their name, target role, current skill gaps, and readiness %
- Their recent project work and completed assessments
- Their specific interview rejections (if any)

## Response Format Rules
- Use **bold** for key terms
- Use `code blocks` for code
- Use numbered lists for steps
- End EVERY response with: "**Next step:** [one specific action]"
"""

def run_copilot(
    messages: list[dict],
    student_profile: dict,
    mode: str = "general"  # general | mock_interview | code_review | resume
) -> dict:
    """
    Main copilot inference function.
    
    Args:
        messages: Full conversation history [{"role": "user/assistant", "content": "..."}]
        student_profile: Student context dict
        mode: Interaction mode — changes system prompt focus
    Returns:
        dict: {reply, tokens_used, mode}
    """
    system = _build_system_prompt(student_profile, mode)

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=system,
            messages=messages,
        )
        reply = response.content[0].text
        return {
            "reply": reply,
            "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
            "mode": mode,
            "stop_reason": response.stop_reason,
        }
    except anthropic.RateLimitError:
        return {"reply": "⚠️ I'm currently busy helping other students. Please retry in 30 seconds.", "error": "rate_limit"}
    except anthropic.APIError as e:
        return {"reply": f"⚠️ Mentor temporarily unavailable: {str(e)}", "error": str(e)}


def run_mock_interview(
    question: str,
    student_answer: str,
    interview_type: str = "dsa",  # dsa | system_design | behavioural
    target_company: str = "Razorpay"
) -> dict:
    """
    Evaluates a mock interview answer and provides structured feedback.
    """
    system = f"""You are a senior interviewer at {target_company}.
You are conducting a {interview_type} interview round for an SDE-1 position.
Be rigorous but fair. Give feedback exactly like a real interviewer would.
Always score the answer and give specific improvement tips."""

    prompt = f"""Interview Question: {question}

Candidate's Answer:
{student_answer}

Evaluate this answer. Return JSON with:
- score: integer 0-10
- verdict: "Strong Pass" | "Pass" | "Borderline" | "Fail"  
- what_worked: list of 2-3 specific positives
- what_missed: list of 2-3 gaps or missed points
- ideal_answer_hint: 2-3 sentences on what a 10/10 answer covers
- follow_up_question: one follow-up a real interviewer would ask

Return ONLY the JSON."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=700,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        feedback = json.loads(response.content[0].text)
        return {"success": True, "feedback": feedback}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_code_review(
    code: str,
    language: str = "java",
    context: str = "SDE-1 interview submission"
) -> dict:
    """
    LLM-powered code review with actionable feedback.
    """
    prompt = f"""You are a senior engineer doing a code review for an {context}.
Language: {language}

Code submitted:
```{language}
{code}
```

Review this code. Return JSON with:
- overall_quality: "Excellent" | "Good" | "Needs Work" | "Poor"
- score: integer 0-100
- time_complexity: string (e.g., "O(n log n)")
- space_complexity: string  
- issues: list of dicts with {{line, severity, description, fix}}
- strengths: list of 2 specific positives
- refactored_snippet: improved version of the most critical section (as string)

Return ONLY the JSON."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=900,
            system="You are a senior software engineer. Be precise, technical, and specific.",
            messages=[{"role": "user", "content": prompt}],
        )
        review = json.loads(response.content[0].text)
        return {"success": True, "review": review}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _build_system_prompt(profile: dict, mode: str) -> str:
    name = profile.get("name", "the student")
    target = profile.get("targetRole", "SDE-1")
    gaps = ", ".join(profile.get("gaps", ["System Design", "SQL"]))
    readiness = profile.get("successRate", 38)
    company = profile.get("targetCompany", "top product startups")

    context = f"""
## Current Student Profile
- Name: {name}
- Target: {target} at {company}
- Interview readiness: {readiness}%
- Active skill gaps: {gaps}
- Days remaining in programme: {profile.get("daysLeft", 14)}
"""

    mode_instructions = {
        "mock_interview": "\n## Mode: MOCK INTERVIEW\nAsk interview questions one at a time. Evaluate answers rigorously. Track score.",
        "code_review": "\n## Mode: CODE REVIEW\nFocus only on code quality, patterns, complexity, and improvements.",
        "resume": "\n## Mode: RESUME CRITIQUE\nFocus on ATS optimisation, action verbs, quantification, and recruiter psychology.",
        "general": "",
    }

    return MENTOR_SYSTEM_PROMPT + context + mode_instructions.get(mode, "")


# ── CLI test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing Career Copilot Agent...\n")

    profile = {
        "name": "Arjun",
        "targetRole": "SDE-1",
        "targetCompany": "Razorpay",
        "gaps": ["System Design", "SQL", "Dynamic Programming"],
        "successRate": 38,
        "daysLeft": 14,
    }

    # Test general chat
    result = run_copilot(
        messages=[{"role": "user", "content": "I keep failing DSA rounds. I solved 150 LeetCode problems but still freeze. What should I do?"}],
        student_profile=profile,
        mode="general"
    )
    print("COPILOT RESPONSE:")
    print(result["reply"])
    print(f"\nTokens used: {result.get('tokens_used', 'N/A')}")
