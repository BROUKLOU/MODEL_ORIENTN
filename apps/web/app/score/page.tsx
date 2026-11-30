"use client";

import { useState } from "react";

type ScoreReponse = {
  filiere?: string;
  total?: number;
  filieres?: Record<string, number>;
};

export default function ScorePage() {
  const [fg, setFg] = useState("");
  const [notes, setNotes] = useState("{}");
  const [resultat, setResultat] = useState<ScoreReponse | null>(null);

  async function calculer() {
    const res = await fetch("http://localhost:8000/score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        fg: Number(fg),
        notes: JSON.parse(notes),
      }),
    });
    if (!res.ok) throw new Error("API indisponible");
    setResultat(await res.json());
  }

  return (
    <main style={{ padding: 24 }}>
      <h1>Calculer le score</h1>

      <label>
        FG
        <input value={fg} onChange={(e) => setFg(e.target.value)} />
      </label>

      <br />

      <label>
        Notes au format JSON
        <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
      </label>

      <br />

      <button onClick={calculer}>Calculer</button>

      {resultat && <pre>{JSON.stringify(resultat, null, 2)}</pre>}
    </main>
  );
}