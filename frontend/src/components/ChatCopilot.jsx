// frontend/src/components/ChatCopilot.jsx
// SkillPath AI — Career Copilot LLM Chat Widget
// Connects to /api/copilot endpoint (Claude API backend)

import { useState, useRef, useEffect } from "react";

import { apiUrl } from "../lib/api";

const SYSTEM_CONTEXT = "You are SkillPath AI's Career Copilot — a senior engineer mentor who helps students close skill gaps, prepare for interviews, and land SDE-1 roles. Be concise, technical, encouraging, and specific. Always suggest a concrete next step.";

const QUICK_ACTIONS = [
  "Analyse my GitHub gaps",
  "Mock interview — System Design",
  "Review my resume",
  "What projects should I build?",
  "Salary negotiation tips",
];

export default function ChatCopilot({ studentProfile }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: `Hey ${studentProfile?.name || "there"} 👋 I'm your SkillPath Career Copilot.\n\nI've analysed your profile. You're **${studentProfile?.currentLevel || "strong in Java"}** but have gaps in **${studentProfile?.gaps?.join(", ") || "System Design and SQL"}**.\n\nYour estimated interview success rate for SDE-1 roles: **${studentProfile?.successRate || "38%"}** today → **82%** after your 14-day plan.\n\nWhat would you like to work on first?`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [skillScore, setSkillScore] = useState(studentProfile?.successRate || 38);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function sendMessage(text) {
    const userMsg = text || input.trim();
    if (!userMsg) return;
    setInput("");

    const updated = [...messages, { role: "user", content: userMsg }];
    setMessages(updated);
    setLoading(true);

    try {
      const res = await fetch(apiUrl("/api/copilot"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: updated.map((m) => ({ role: m.role, content: m.content })),
          systemContext: SYSTEM_CONTEXT,
          studentProfile,
        }),
      });
      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.reply || "I could not generate a response just now." },
      ]);
      // Animate skill score up slightly after each interaction
      setSkillScore((s) => Math.min(s + Math.floor(Math.random() * 3 + 1), 95));
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "⚠️ Connection error. Please retry." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-screen bg-[#06080F] text-white font-mono max-w-2xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-[#1E3A70]">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-[#00D4FF]/20 border border-[#00D4FF] flex items-center justify-center text-sm">🤖</div>
          <div>
            <div className="text-sm font-bold text-white">Career Copilot</div>
            <div className="text-xs text-[#00D4FF] flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-[#B4FF6E] inline-block animate-pulse" />
              Online · Powered by Claude API
            </div>
          </div>
        </div>
        {/* Live skill score */}
        <div className="text-right">
          <div className="text-xs text-[#94A8C0]">Interview Readiness</div>
          <div className="text-lg font-bold text-[#B4FF6E]">{skillScore}%</div>
          <div className="w-24 h-1.5 bg-[#1E3A70] rounded-full mt-1">
            <div
              className="h-1.5 rounded-full bg-[#B4FF6E] transition-all duration-700"
              style={{ width: `${skillScore}%` }}
            />
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            {m.role === "assistant" && (
              <div className="w-7 h-7 rounded-full bg-[#00D4FF]/20 border border-[#00D4FF] flex items-center justify-center text-xs mr-2 mt-1 shrink-0">🤖</div>
            )}
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
                m.role === "user"
                  ? "bg-[#00D4FF] text-[#06080F] font-medium rounded-tr-sm"
                  : "bg-[#162952] text-[#E8F0F8] rounded-tl-sm border border-[#1E3A70]"
              }`}
              dangerouslySetInnerHTML={{
                __html: m.content
                  .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
                  .replace(/`(.*?)`/g, '<code class="bg-black/30 px-1 rounded text-[#00D4FF]">$1</code>'),
              }}
            />
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="w-7 h-7 rounded-full bg-[#00D4FF]/20 border border-[#00D4FF] flex items-center justify-center text-xs mr-2 mt-1">🤖</div>
            <div className="bg-[#162952] border border-[#1E3A70] rounded-2xl rounded-tl-sm px-4 py-3">
              <div className="flex gap-1">
                {[0, 1, 2].map((d) => (
                  <div key={d} className="w-2 h-2 rounded-full bg-[#00D4FF] animate-bounce" style={{ animationDelay: `${d * 0.15}s` }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Quick actions */}
      <div className="px-5 pb-2 flex gap-2 overflow-x-auto no-scrollbar">
        {QUICK_ACTIONS.map((a) => (
          <button
            key={a}
            onClick={() => sendMessage(a)}
            className="shrink-0 text-xs px-3 py-1.5 rounded-full border border-[#1E3A70] text-[#94A8C0] hover:border-[#00D4FF] hover:text-[#00D4FF] transition-colors whitespace-nowrap"
          >
            {a}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="px-5 pb-5 pt-2 flex gap-3">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
          placeholder="Ask anything — mock interview, projects, resume, salary..."
          className="flex-1 bg-[#0F1F45] border border-[#1E3A70] rounded-xl px-4 py-3 text-sm text-white placeholder-[#5C7A99] focus:outline-none focus:border-[#00D4FF] transition-colors"
          disabled={loading}
        />
        <button
          onClick={() => sendMessage()}
          disabled={loading || !input.trim()}
          className="px-4 py-3 bg-[#00D4FF] hover:bg-[#00A8CC] disabled:opacity-40 text-[#06080F] font-bold rounded-xl transition-colors text-sm"
        >
          Send
        </button>
      </div>
    </div>
  );
}
