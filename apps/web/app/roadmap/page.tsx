"use client";

import { useState } from "react";

export default function RoadmapPage() {
  const [matiere, setMatiere] = useState("maths");
  const [niveau, setNiveau] = useState("terminale");
  const [resultat, setResultat] = useState<Record<string, unknown> | null>(null);

  async function generer() {
    const question = `roadmap ${matiere} ${niveau}`;
    const res = await fetch("http://localhost:8000/pluto/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error("API indisponible");
    setResultat(await res.json());
  }

  return (
    <main style={{ padding: 24 }}>
      <h1>Ma roadmap de préparation</h1>

      <label>
        Matière
        <input value={matiere} onChange={(e) => setMatiere(e.target.value)} />
      </label>

      <br />

      <label>
        Niveau
        <input value={niveau} onChange={(e) => setNiveau(e.target.value)} />
      </label>

      <br />

      <button onClick={generer}>Générer</button>

      {resultat && <pre>{JSON.stringify(resultat, null, 2)}</pre>}
    </main>
  );
}