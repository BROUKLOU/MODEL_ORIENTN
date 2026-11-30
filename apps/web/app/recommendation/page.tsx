"use client";

import { useState } from "react";

type Filiere = {
  nom: string;
  seuil: number;
  ecart?: number;
  admissible?: boolean;
};

export default function RecommandationPage() {
  const [total, setTotal] = useState("");
  const [filieresJson, setFilieresJson] = useState("[]");
  const [resultats, setResultats] = useState<Filiere[]>([]);

  async function recommander() {
    const res = await fetch("http://localhost:8000/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        total: Number(total),
        filieres: JSON.parse(filieresJson),
      }),
    });
    if (!res.ok) throw new Error("API indisponible");
    setResultats(await res.json());
  }

  return (
    <main style={{ padding: 24 }}>
      <h1>Recommandation des filières</h1>

      <label>
        Score T
        <input value={total} onChange={(e) => setTotal(e.target.value)} />
      </label>

      <br />

      <label>
        Filières et seuils officiels au format JSON
        <textarea
          value={filieresJson}
          onChange={(e) => setFilieresJson(e.target.value)}
        />
      </label>

      <br />

      <button onClick={recommander}>Recommander</button>

      <ul>
        {resultats.map((f, i) => (
          <li key={i}>
            {f.nom} — écart {f.ecart} — admissible : {String(f.admissible)}
          </li>
        ))}
      </ul>
    </main>
  );
}