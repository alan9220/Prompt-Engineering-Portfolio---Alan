import { DemoPanel } from "@/components/DemoPanel";

export const metadata = {
  title: "Live Demo | Agent Ops",
};

export default function DemoPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="text-3xl font-bold text-white">Live Demo</h1>
      <p className="mt-2 text-slate-400">
        Run multi-agent workflows, search the knowledge base, and inspect execution history.
        Start the API on port 8000 first.
      </p>
      <DemoPanel />
    </div>
  );
}
