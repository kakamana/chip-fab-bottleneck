"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

const EVENT_TYPES = [
  "earthquake", "fire", "export-control", "sanctions",
  "strike", "power-cut", "water-restriction", "cyber",
] as const;
const COUNTRIES = ["TWN", "KOR", "CHN", "JPN", "USA", "DEU", "ISR", "SGP", "IRL", "MYS", "NLD", "FRA"];
const NODES = [3, 5, 7, 10, 14, 22, 28, 40, 65, 90, 130, 180];

type EventInput = { event_type: string; country: string; severity: number };
type Assess = {
  bottleneck_score: number;
  leadtime_days: number;
  mitigations: string[];
  disclaimer: string;
};

export default function Home() {
  const [chipNode, setChipNode] = useState<number>(7);
  const [events, setEvents] = useState<EventInput[]>([
    { event_type: "earthquake", country: "TWN", severity: 4 },
  ]);
  const [result, setResult] = useState<Assess | null>(null);
  const [loading, setLoading] = useState(false);

  function updateEvent(i: number, patch: Partial<EventInput>) {
    setEvents((es) => es.map((e, idx) => (idx === i ? { ...e, ...patch } : e)));
  }
  function addEvent() {
    setEvents((es) => [...es, { event_type: "fire", country: "USA", severity: 2 }]);
  }
  function removeEvent(i: number) {
    setEvents((es) => es.filter((_, idx) => idx !== i));
  }

  async function run() {
    setLoading(true);
    const res = await fetch(`${API}/assess`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chip_node: chipNode, scenario: { events } }),
    });
    setResult(await res.json());
    setLoading(false);
  }

  return (
    <main className="min-h-screen p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold">Chip Fab Bottleneck Model</h1>
      <p className="opacity-70 mb-6">
        Build a geopolitical scenario, see expected lead-time impact and mitigations.
      </p>

      <section className="rounded-2xl border p-4 mb-4">
        <div className="text-xs uppercase opacity-60 mb-2">Target chip node (nm)</div>
        <select
          className="border rounded px-2 py-1"
          value={chipNode}
          onChange={(e) => setChipNode(Number(e.target.value))}
        >
          {NODES.map((n) => (
            <option key={n} value={n}>{n} nm</option>
          ))}
        </select>
      </section>

      <section className="rounded-2xl border p-4 mb-4">
        <div className="flex items-center justify-between mb-2">
          <div className="text-xs uppercase opacity-60">Scenario events</div>
          <button onClick={addEvent} className="text-sm underline">+ add event</button>
        </div>
        {events.map((ev, i) => (
          <div key={i} className="flex flex-wrap gap-2 items-center mb-2">
            <select
              value={ev.event_type}
              onChange={(e) => updateEvent(i, { event_type: e.target.value })}
              className="border rounded px-2 py-1"
            >
              {EVENT_TYPES.map((t) => (<option key={t}>{t}</option>))}
            </select>
            <select
              value={ev.country}
              onChange={(e) => updateEvent(i, { country: e.target.value })}
              className="border rounded px-2 py-1"
            >
              {COUNTRIES.map((c) => (<option key={c}>{c}</option>))}
            </select>
            <input
              type="number" min={1} max={5} value={ev.severity}
              onChange={(e) => updateEvent(i, { severity: Number(e.target.value) })}
              className="border rounded px-2 py-1 w-20"
            />
            <button onClick={() => removeEvent(i)} className="text-xs opacity-60">remove</button>
          </div>
        ))}
      </section>

      <button
        onClick={run}
        disabled={loading}
        className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
      >
        {loading ? "Assessing..." : "Run scenario"}
      </button>

      {result && (
        <>
          <div className="mt-8 grid grid-cols-2 gap-4">
            <Stat label="Bottleneck score" value={result.bottleneck_score.toFixed(3)} />
            <Stat label="Lead-time (days)" value={result.leadtime_days.toFixed(0)} />
          </div>
          <div className="mt-6 rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60">Top mitigations</div>
            <ul className="mt-2 list-disc list-inside">
              {result.mitigations.map((m, i) => (<li key={i}>{m}</li>))}
            </ul>
          </div>
          <p className="mt-6 text-xs opacity-60 italic">{result.disclaimer}</p>
        </>
      )}
    </main>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border p-4">
      <div className="text-xs uppercase tracking-wide opacity-60">{label}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
    </div>
  );
}
