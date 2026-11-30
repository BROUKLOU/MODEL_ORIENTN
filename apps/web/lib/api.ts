const API = "http://localhost:8000";
export type Faculty = {
  nom: string;
  universite: string;
  gouvernorat: string;
  lat: string;
  lon: string;
  source: string;
  trust: string;
};

export async function askPluto(question: string) {
  const res = await fetch(`${API}/pluto/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error("API indisponible");
  return res.json();
}

export async function getFaculties(): Promise<Faculty[]> {
  const res = await fetch(`${API}/faculties`);
  if (!res.ok) throw new Error("API indisponible");
  return res.json();
}