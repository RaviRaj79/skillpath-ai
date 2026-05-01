import Link from "next/link";

const demoPages = [
  {
    href: "/onboarding",
    title: "Student onboarding",
    description: "Adaptive skill quiz that calls the Flask analysis API.",
  },
  {
    href: "/dashboard",
    title: "Skill dashboard",
    description: "Visual gap heatmap with roadmap CTA.",
  },
  {
    href: "/copilot",
    title: "Career copilot",
    description: "Chat interface connected to the mentor endpoint.",
  },
  {
    href: "/employer",
    title: "Employer portal",
    description: "Candidate intelligence and fit scoring view.",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-[#06080F] text-white px-6 py-12">
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 max-w-2xl">
          <div className="mb-3 inline-flex rounded-full border border-[#1E3A70] px-3 py-1 text-xs tracking-[0.2em] text-[#00D4FF]">
            SKILLPATH AI
          </div>
          <h1 className="mb-4 text-5xl font-bold leading-tight">Career acceleration demos, restored into a runnable app shell.</h1>
          <p className="text-base text-[#94A8C0]">
            This frontend now has a valid Next.js scaffold around the original UI source, so each feature page can be opened directly while the Flask backend runs on port 5000.
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-2">
          {demoPages.map((page) => (
            <Link
              key={page.href}
              href={page.href}
              className="rounded-3xl border border-[#1E3A70] bg-[linear-gradient(135deg,rgba(0,212,255,0.08),rgba(12,20,40,0.9))] p-6 transition-transform duration-200 hover:-translate-y-1 hover:border-[#00D4FF]"
            >
              <div className="mb-3 text-sm uppercase tracking-[0.2em] text-[#00D4FF]">Open demo</div>
              <h2 className="mb-2 text-2xl font-bold">{page.title}</h2>
              <p className="text-sm text-[#94A8C0]">{page.description}</p>
            </Link>
          ))}
        </div>
      </div>
    </main>
  );
}
