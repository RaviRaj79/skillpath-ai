// frontend/src/components/EmployerDashboard.jsx
// SkillPath AI — Employer Intelligence Dashboard
// Shows verified candidate skill profiles ranked by AI fit score

import { useState } from "react";

const MOCK_CANDIDATES = [
  {
    id: 1, name: "Arjun Mehta", college: "IIIT Nagpur", role: "SDE-1",
    fitScore: 92, readiness: 88,
    skills: { dsa: 82, sql: 78, systemDesign: 74, api: 90, testing: 72 },
    projects: ["Distributed URL Shortener", "Real-time Analytics Dashboard"],
    avgProjectScore: 87, daysOnPlatform: 12, status: "Available Now",
    badge: "🏆 Top 5%", salary: "₹18–22 LPA",
  },
  {
    id: 2, name: "Priya Sharma", college: "VIT Vellore", role: "SDE-1",
    fitScore: 85, readiness: 80,
    skills: { dsa: 75, sql: 88, systemDesign: 62, api: 84, testing: 80 },
    projects: ["E-commerce Analytics Dashboard", "LRU Cache API"],
    avgProjectScore: 82, daysOnPlatform: 14, status: "Available Now",
    badge: "⭐ SQL Expert", salary: "₹15–19 LPA",
  },
  {
    id: 3, name: "Rahul Verma", college: "Amity University", role: "SDE-1",
    fitScore: 78, readiness: 72,
    skills: { dsa: 70, sql: 65, systemDesign: 80, api: 78, testing: 60 },
    projects: ["Notification System (pub-sub)", "Payment Gateway Test Suite"],
    avgProjectScore: 78, daysOnPlatform: 10, status: "In Programme",
    badge: "🎯 System Design", salary: "₹14–18 LPA",
  },
  {
    id: 4, name: "Sneha Patel", college: "DAIICT Gandhinagar", role: "SDE-1",
    fitScore: 71, readiness: 68,
    skills: { dsa: 85, sql: 60, systemDesign: 55, api: 72, testing: 65 },
    projects: ["LRU Cache API"],
    avgProjectScore: 74, daysOnPlatform: 6, status: "In Programme",
    badge: null, salary: "₹13–16 LPA",
  },
];

const SKILLS_DISPLAY = [
  { key: "dsa",          label: "DSA",           col: "#00D4FF" },
  { key: "sql",          label: "SQL",           col: "#B4FF6E" },
  { key: "systemDesign", label: "Sys Design",    col: "#9B72FF" },
  { key: "api",          label: "API Design",    col: "#FFB347" },
  { key: "testing",      label: "Testing",       col: "#FF5C8A" },
];

function ScoreBar({ value, color }) {
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 bg-[#162952] rounded-full overflow-hidden">
        <div className="h-full rounded-full transition-all" style={{ width: `${value}%`, background: color }} />
      </div>
      <span className="text-xs font-bold w-7 text-right" style={{ color }}>{value}</span>
    </div>
  );
}

export default function EmployerDashboard({ companyName = "Razorpay" }) {
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  const filtered = MOCK_CANDIDATES.filter((c) => {
    const matchesFilter = filter === "all" || (filter === "available" && c.status === "Available Now");
    const matchesSearch = c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.projects.some((p) => p.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesFilter && matchesSearch;
  });

  return (
    <div className="min-h-screen bg-[#06080F] text-white font-mono p-6">
      {/* Header */}
      <div className="flex items-start justify-between mb-8">
        <div>
          <div className="text-xs text-[#00D4FF] tracking-widest mb-1">EMPLOYER PORTAL · {companyName.toUpperCase()}</div>
          <h1 className="text-3xl font-bold text-white">Talent Intelligence</h1>
          <p className="text-[#94A8C0] text-sm mt-1">Verified skill scores · AI-matched candidates · Zero recruiter guesswork</p>
        </div>
        <div className="flex gap-4">
          {[
            { l: "Active Candidates", v: "4", col: "#00D4FF" },
            { l: "Avg Fit Score",     v: "81%", col: "#B4FF6E" },
            { l: "Available Now",     v: "2",  col: "#FFB347" },
          ].map(({ l, v, col }) => (
            <div key={l} className="bg-[#0F1F45] rounded-xl px-4 py-3 text-center min-w-[90px]">
              <div className="text-2xl font-bold" style={{ color: col }}>{v}</div>
              <div className="text-xs text-[#5C7A99] mt-0.5">{l}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-3 mb-5">
        <input
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search by name or project..."
          className="bg-[#0F1F45] border border-[#1E3A70] rounded-xl px-4 py-2 text-sm text-white placeholder-[#5C7A99] focus:outline-none focus:border-[#00D4FF] w-64"
        />
        {["all", "available"].map((f) => (
          <button key={f} onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-xl text-sm transition-all ${filter === f ? "bg-[#00D4FF] text-[#06080F] font-bold" : "border border-[#1E3A70] text-[#94A8C0] hover:border-[#00D4FF]"}`}>
            {f === "all" ? "All Candidates" : "Available Now"}
          </button>
        ))}
      </div>

      <div className="flex gap-5">
        {/* Candidate list */}
        <div className="flex-1 space-y-3">
          {filtered.map((c) => (
            <div key={c.id} onClick={() => setSelected(c)}
              className={`rounded-xl p-4 cursor-pointer transition-all border ${selected?.id === c.id ? "border-[#00D4FF] bg-[#0F1F45]" : "border-[#1E3A70] bg-[#0B1120] hover:border-[#1E3A70]"}`}>
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-[#162952] border border-[#1E3A70] flex items-center justify-center text-lg">
                    {c.name.charAt(0)}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-white">{c.name}</span>
                      {c.badge && <span className="text-xs bg-[#FFB347]/20 text-[#FFB347] px-2 py-0.5 rounded-full">{c.badge}</span>}
                    </div>
                    <div className="text-xs text-[#5C7A99]">{c.college} · {c.role}</div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-[#B4FF6E]">{c.fitScore}%</div>
                  <div className="text-xs text-[#5C7A99]">AI Fit Score</div>
                  <div className={`text-xs mt-1 px-2 py-0.5 rounded-full ${c.status === "Available Now" ? "bg-[#B4FF6E]/20 text-[#B4FF6E]" : "bg-[#FFB347]/20 text-[#FFB347]"}`}>
                    {c.status}
                  </div>
                </div>
              </div>

              {/* Skill bars */}
              <div className="space-y-1.5">
                {SKILLS_DISPLAY.map(({ key, label, col }) => (
                  <div key={key} className="flex items-center gap-3">
                    <span className="text-xs text-[#5C7A99] w-20 shrink-0">{label}</span>
                    <ScoreBar value={c.skills[key]} color={col} />
                  </div>
                ))}
              </div>

              {/* Projects */}
              <div className="flex flex-wrap gap-1.5 mt-3">
                {c.projects.map((p) => (
                  <span key={p} className="text-xs bg-[#162952] text-[#94A8C0] px-2 py-0.5 rounded">
                    📦 {p}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Detail panel */}
        {selected && (
          <div className="w-72 shrink-0 bg-[#0F1F45] rounded-xl border border-[#1E3A70] p-5 h-fit sticky top-6">
            <div className="text-center mb-4">
              <div className="w-16 h-16 rounded-full bg-[#162952] border-2 border-[#00D4FF] flex items-center justify-center text-3xl mx-auto mb-2">
                {selected.name.charAt(0)}
              </div>
              <div className="font-bold text-lg text-white">{selected.name}</div>
              <div className="text-xs text-[#5C7A99]">{selected.college}</div>
              {selected.badge && (
                <div className="mt-1 inline-block text-xs bg-[#FFB347]/20 text-[#FFB347] px-2 py-0.5 rounded-full">{selected.badge}</div>
              )}
            </div>

            <div className="space-y-3 mb-5">
              {[
                { l: "AI Fit Score",       v: `${selected.fitScore}%`,       col: "#B4FF6E" },
                { l: "Interview Readiness",v: `${selected.readiness}%`,      col: "#00D4FF" },
                { l: "Avg Project Score",  v: `${selected.avgProjectScore}%`,col: "#9B72FF" },
                { l: "Days on Platform",   v: `${selected.daysOnPlatform}d`, col: "#FFB347" },
                { l: "Expected Salary",    v: selected.salary,               col: "#94A8C0" },
              ].map(({ l, v, col }) => (
                <div key={l} className="flex justify-between">
                  <span className="text-xs text-[#5C7A99]">{l}</span>
                  <span className="text-xs font-bold" style={{ color: col }}>{v}</span>
                </div>
              ))}
            </div>

            <button className="w-full py-2.5 bg-[#00D4FF] hover:bg-[#00A8CC] text-[#06080F] font-bold text-sm rounded-xl transition-colors mb-2">
              Schedule Interview
            </button>
            <button className="w-full py-2.5 border border-[#1E3A70] hover:border-[#00D4FF] text-[#94A8C0] hover:text-[#00D4FF] text-sm rounded-xl transition-colors">
              View Full Profile
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
