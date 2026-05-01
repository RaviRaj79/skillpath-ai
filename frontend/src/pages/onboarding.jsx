// frontend/src/pages/onboarding.jsx
// SkillPath AI — 8-Minute Adaptive Skill Onboarding
// Collects GitHub username OR walks through quiz, then calls /api/skills/analyse

import { useState } from "react";

import { apiUrl } from "../lib/api";

const QUIZ_STEPS = [
  {
    id: "intro", type: "intro",
    title: "Let's map your skill gaps",
    sub: "8 questions · 8 minutes · Instant personalised roadmap",
  },
  {
    id: "github", type: "input",
    question: "What's your GitHub username? (Optional but recommended)",
    placeholder: "e.g. arjun-mehta-dev",
    hint: "We'll analyse your repos for language diversity, commit activity, and project quality.",
    skip: true,
  },
  {
    id: "target_role", type: "choice",
    question: "What role are you targeting?",
    options: ["SDE-1 (Backend)", "SDE-1 (Full Stack)", "Data Engineer", "DevOps / Platform", "Not sure yet"],
  },
  {
    id: "target_company", type: "choice",
    question: "What type of company are you targeting?",
    options: ["Top-tier Indian startup (Razorpay, CRED, Zepto)", "Mid-stage startup (Series A–C)", "MNC / Big Tech (Google, Microsoft)", "Any — just get me hired"],
  },
  {
    id: "quiz_dsa", type: "scale",
    question: "How confident are you with Data Structures & Algorithms?",
    low: "Can barely implement a linked list",
    high: "Ace hard LeetCode problems",
    sub: "Think about your last interview attempt — be honest.",
  },
  {
    id: "quiz_sql", type: "scale",
    question: "How confident are you with SQL & Databases?",
    low: "Know basic SELECT/WHERE",
    high: "Write complex window functions, optimise slow queries",
    sub: "Tested in 80% of backend SDE-1 rounds.",
  },
  {
    id: "quiz_system_design", type: "scale",
    question: "How confident are you with System Design?",
    low: "Never attempted a design question",
    high: "Can design Instagram/Twitter end-to-end",
    sub: "The #1 gap for Tier-2/3 college students.",
  },
  {
    id: "quiz_api", type: "scale",
    question: "How confident are you with building REST APIs?",
    low: "Never built a backend API",
    high: "Production APIs with auth, rate limiting, and docs",
  },
  {
    id: "timeline", type: "choice",
    question: "When do you need to be placed by?",
    options: ["ASAP (within 2 weeks)", "1 month", "2–3 months", "No pressure — just learning"],
  },
];

export default function OnboardingPage({ onComplete }) {
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(false);
  const [scaleVal, setScaleVal] = useState(50);

  const current = QUIZ_STEPS[step];
  const progress = (step / (QUIZ_STEPS.length - 1)) * 100;

  function handleAnswer(value) {
    const updated = { ...answers, [current.id]: value };
    setAnswers(updated);
    if (step < QUIZ_STEPS.length - 1) {
      setStep(step + 1);
      setScaleVal(50);
    } else {
      submitAnalysis(updated);
    }
  }

  async function submitAnalysis(allAnswers) {
    setLoading(true);
    try {
      const res = await fetch(apiUrl("/api/skills/analyse"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          github_username: allAnswers.github || null,
          quiz_answers: {
            quiz_dsa:           allAnswers.quiz_dsa || 50,
            quiz_sql:           allAnswers.quiz_sql || 40,
            quiz_system_design: allAnswers.quiz_system_design || 30,
            quiz_api_design:    allAnswers.quiz_api || 60,
          },
          target_role:    allAnswers.target_role || "SDE-1",
          target_company: allAnswers.target_company || null,
        }),
      });
      const data = await res.json();
      onComplete?.({ answers: allAnswers, analysis: data });
    } catch {
      // Demo fallback
      onComplete?.({
        answers: allAnswers,
        analysis: {
          gap_map: [
            { skill: "System Design", current: 25, required: 65, gap: 40 },
            { skill: "SQL",           current: 40, required: 75, gap: 35 },
            { skill: "DSA",           current: 55, required: 80, gap: 25 },
          ],
          interview_readiness: 38,
          roadmap: {
            "days_1_5":   "Fix System Design — build Distributed URL Shortener",
            "days_6_10":  "Fix SQL — build Real-time Analytics Dashboard",
            "days_11_14": "Portfolio + mock interviews + employer matching",
          },
        },
      });
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-[#06080F] flex flex-col items-center justify-center text-white font-mono">
        <div className="text-4xl mb-6 animate-spin">⚙️</div>
        <div className="text-xl font-bold text-[#00D4FF] mb-2">Analysing your profile...</div>
        <div className="text-sm text-[#94A8C0]">Building your personalised 14-day roadmap</div>
        <div className="mt-8 w-48 h-1.5 bg-[#162952] rounded-full overflow-hidden">
          <div className="h-full bg-[#00D4FF] rounded-full animate-pulse" style={{ width: "70%" }} />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#06080F] flex flex-col items-center justify-center p-6 font-mono text-white">
      <div className="w-full max-w-lg">
        {/* Progress */}
        {step > 0 && (
          <div className="mb-8">
            <div className="flex justify-between text-xs text-[#5C7A99] mb-2">
              <span>Step {step} of {QUIZ_STEPS.length - 1}</span>
              <span>{Math.round(progress)}% complete</span>
            </div>
            <div className="h-1.5 bg-[#162952] rounded-full overflow-hidden">
              <div className="h-full bg-[#00D4FF] rounded-full transition-all duration-500" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}

        {/* Intro step */}
        {current.type === "intro" && (
          <div className="text-center">
            <div className="text-5xl mb-6">🎯</div>
            <h1 className="text-3xl font-bold text-white mb-3">{current.title}</h1>
            <p className="text-[#94A8C0] mb-2">{current.sub}</p>
            <p className="text-sm text-[#5C7A99] mb-8">
              We'll map your exact skill gaps vs. your target role and give you a personalised 14-day plan. No fluff.
            </p>
            <button onClick={() => setStep(1)} className="w-full py-4 bg-[#00D4FF] hover:bg-[#00A8CC] text-[#06080F] font-bold text-lg rounded-xl transition-colors">
              Start — Takes 8 Minutes →
            </button>
          </div>
        )}

        {/* Input step (GitHub) */}
        {current.type === "input" && (
          <div>
            <div className="text-[#00D4FF] text-xs tracking-widest mb-3">STEP {step}</div>
            <h2 className="text-xl font-bold text-white mb-2">{current.question}</h2>
            <p className="text-sm text-[#5C7A99] mb-6">{current.hint}</p>
            <input
              placeholder={current.placeholder}
              className="w-full bg-[#0F1F45] border border-[#1E3A70] rounded-xl px-4 py-3 text-white text-sm placeholder-[#5C7A99] focus:outline-none focus:border-[#00D4FF] mb-4"
              onKeyDown={(e) => e.key === "Enter" && handleAnswer(e.target.value)}
            />
            <button onClick={(e) => handleAnswer(e.target.previousElementSibling?.value || "")}
              className="w-full py-3 bg-[#00D4FF] hover:bg-[#00A8CC] text-[#06080F] font-bold rounded-xl transition-colors mb-3">
              Continue →
            </button>
            {current.skip && (
              <button onClick={() => handleAnswer("")} className="w-full py-2 text-[#5C7A99] hover:text-[#94A8C0] text-sm transition-colors">
                Skip — take the quiz instead
              </button>
            )}
          </div>
        )}

        {/* Choice step */}
        {current.type === "choice" && (
          <div>
            <div className="text-[#00D4FF] text-xs tracking-widest mb-3">STEP {step}</div>
            <h2 className="text-xl font-bold text-white mb-6">{current.question}</h2>
            <div className="space-y-3">
              {current.options.map((opt) => (
                <button key={opt} onClick={() => handleAnswer(opt)}
                  className="w-full text-left px-5 py-4 bg-[#0F1F45] border border-[#1E3A70] hover:border-[#00D4FF] hover:bg-[#162952] rounded-xl text-sm text-white transition-all">
                  {opt}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Scale step */}
        {current.type === "scale" && (
          <div>
            <div className="text-[#00D4FF] text-xs tracking-widest mb-3">STEP {step}</div>
            <h2 className="text-xl font-bold text-white mb-2">{current.question}</h2>
            {current.sub && <p className="text-sm text-[#5C7A99] mb-6">{current.sub}</p>}
            <div className="bg-[#0F1F45] rounded-xl p-6 mb-6">
              <div className="flex justify-between text-xs text-[#5C7A99] mb-3">
                <span className="w-32">{current.low}</span>
                <span className="text-2xl font-bold text-[#00D4FF]">{scaleVal}%</span>
                <span className="w-32 text-right">{current.high}</span>
              </div>
              <input type="range" min="10" max="95" step="5" value={scaleVal}
                onChange={(e) => setScaleVal(Number(e.target.value))}
                className="w-full accent-[#00D4FF]" />
              <div className="flex justify-between text-xs text-[#5C7A99] mt-1">
                <span>10%</span><span>50%</span><span>95%</span>
              </div>
            </div>
            <button onClick={() => handleAnswer(scaleVal)}
              className="w-full py-3 bg-[#00D4FF] hover:bg-[#00A8CC] text-[#06080F] font-bold rounded-xl transition-colors">
              Continue →
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
