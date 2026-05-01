// frontend/src/components/SkillHeatmap.jsx
// SkillPath AI — Visual Skill Gap Heatmap
// Shows student competency vs. target role requirements

import { useState } from "react";

const SKILL_CATEGORIES = {
  "Data Structures & Algorithms": [
    { skill: "Arrays & Strings",     current: 85, required: 90 },
    { skill: "Trees & Graphs",       current: 55, required: 85 },
    { skill: "Dynamic Programming",  current: 30, required: 80 },
    { skill: "System Design",        current: 20, required: 75 },
  ],
  "Backend Engineering": [
    { skill: "REST API Design",      current: 75, required: 85 },
    { skill: "SQL & Databases",      current: 40, required: 80 },
    { skill: "Microservices",        current: 25, required: 70 },
    { skill: "Caching (Redis)",      current: 15, required: 65 },
  ],
  "Dev Practices": [
    { skill: "Git & CI/CD",          current: 80, required: 80 },
    { skill: "Unit Testing",         current: 45, required: 75 },
    { skill: "Code Review",          current: 50, required: 70 },
    { skill: "Docker / K8s",         current: 20, required: 60 },
  ],
};

function getColor(current, required) {
  const gap = required - current;
  if (gap <= 0) return { bar: "#B4FF6E", bg: "#B4FF6E20", label: "✓ Met",    text: "#B4FF6E" };
  if (gap <= 15) return { bar: "#FFB347", bg: "#FFB34720", label: "⚠ Close",  text: "#FFB347" };
  return { bar: "#FF5C8A",  bg: "#FF5C8A20", label: "✗ Gap",   text: "#FF5C8A" };
}

export default function SkillHeatmap({ role = "SDE-1 @ Razorpay", onStartProject }) {
  const [activeCategory, setActiveCategory] = useState(Object.keys(SKILL_CATEGORIES)[0]);
  const skills = SKILL_CATEGORIES[activeCategory];

  // Overall readiness score
  const allSkills = Object.values(SKILL_CATEGORIES).flat();
  const readiness = Math.round(
    allSkills.reduce((sum, s) => sum + Math.min(s.current / s.required, 1), 0) / allSkills.length * 100
  );

  const criticalGaps = allSkills
    .filter((s) => s.required - s.current > 20)
    .sort((a, b) => (b.required - b.current) - (a.required - a.current))
    .slice(0, 3);

  return (
    <div className="bg-[#0B1120] min-h-screen p-6 font-mono text-white">
      {/* Top bar */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Skill Gap Analysis</h1>
          <p className="text-[#94A8C0] text-sm mt-1">Target Role: <span className="text-[#00D4FF]">{role}</span></p>
        </div>
        <div className="text-right">
          <div className="text-xs text-[#94A8C0] mb-1">Interview Readiness</div>
          <div className={`text-4xl font-bold ${readiness >= 70 ? "text-[#B4FF6E]" : readiness >= 50 ? "text-[#FFB347]" : "text-[#FF5C8A]"}`}>
            {readiness}%
          </div>
        </div>
      </div>

      {/* Critical gaps alert */}
      {criticalGaps.length > 0 && (
        <div className="bg-[#FF5C8A]/10 border border-[#FF5C8A]/30 rounded-xl p-4 mb-6">
          <div className="text-sm font-bold text-[#FF5C8A] mb-2">🚨 Critical Gaps — Fix These First</div>
          <div className="flex flex-wrap gap-2">
            {criticalGaps.map(({ skill, current, required }) => (
              <div key={skill} className="text-xs bg-[#FF5C8A]/20 text-[#FF5C8A] px-3 py-1 rounded-full">
                {skill} ({current}% → {required}% needed)
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Category tabs */}
      <div className="flex gap-2 mb-5 overflow-x-auto pb-1">
        {Object.keys(SKILL_CATEGORIES).map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`shrink-0 text-xs px-4 py-2 rounded-full transition-all ${
              activeCategory === cat
                ? "bg-[#00D4FF] text-[#06080F] font-bold"
                : "border border-[#1E3A70] text-[#94A8C0] hover:border-[#00D4FF] hover:text-[#00D4FF]"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Skill bars */}
      <div className="space-y-4 mb-6">
        {skills.map(({ skill, current, required }) => {
          const { bar, bg, label, text } = getColor(current, required);
          return (
            <div key={skill} className="bg-[#0F1F45] rounded-xl p-4">
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm font-medium text-white">{skill}</span>
                <span className={`text-xs font-bold px-2 py-0.5 rounded-full`} style={{ background: bg, color: text }}>
                  {label}
                </span>
              </div>
              <div className="relative">
                {/* Background track */}
                <div className="h-3 bg-[#162952] rounded-full overflow-hidden">
                  {/* Current level */}
                  <div className="h-full rounded-full transition-all duration-700" style={{ width: `${current}%`, background: bar }} />
                </div>
                {/* Required marker */}
                <div
                  className="absolute top-0 h-3 w-0.5 bg-white/50"
                  style={{ left: `${required}%` }}
                />
              </div>
              <div className="flex justify-between text-xs text-[#5C7A99] mt-1.5">
                <span>Your level: <strong style={{ color: bar }}>{current}%</strong></span>
                <span>Required: <strong className="text-white">{required}%</strong></span>
              </div>
            </div>
          );
        })}
      </div>

      {/* 14-day roadmap CTA */}
      <div className="bg-gradient-to-r from-[#00D4FF]/10 to-[#9B72FF]/10 border border-[#00D4FF]/30 rounded-xl p-5">
        <div className="flex items-start justify-between">
          <div>
            <div className="text-base font-bold text-white mb-1">🗓️ Your 14-Day AI Roadmap is Ready</div>
            <div className="text-sm text-[#94A8C0]">
              3 live projects assigned · Mock interviews scheduled · Portfolio builder queued
            </div>
          </div>
          <button
            onClick={onStartProject}
            className="ml-4 shrink-0 px-5 py-2.5 bg-[#00D4FF] hover:bg-[#00A8CC] text-[#06080F] font-bold text-sm rounded-xl transition-colors"
          >
            Start Now →
          </button>
        </div>
      </div>
    </div>
  );
}
