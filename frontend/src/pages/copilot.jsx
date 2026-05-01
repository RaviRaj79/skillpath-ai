import ChatCopilot from "../components/ChatCopilot";

const studentProfile = {
  name: "Aarav",
  currentLevel: "shipping small backend services",
  gaps: ["System Design", "SQL", "Testing"],
  successRate: 38,
  targetRole: "SDE-1",
};

export default function CopilotPage() {
  return <ChatCopilot studentProfile={studentProfile} />;
}
