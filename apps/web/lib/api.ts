const API = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

export type ChatEtat = Record<string, unknown> | null;
export type ChatAction = { label: string; message: string };
export type ChatLink = { label: string; url: string };
export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  actions?: ChatAction[];
  links?: ChatLink[];
};

type ChatResponse = {
  reponse: string;
  etat: ChatEtat;
  sources?: string[];
  actions?: ChatAction[];
  links?: ChatLink[];
};

export type Faculty = {
  nom: string;
  universite: string;
  gouvernorat: string;
  lat: string;
  lon: string;
  source: string;
  trust: string;
};

export async function askPluto(
  question: string,
  historique: ChatMessage[] = [],
  etat: ChatEtat = null,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  const res = await fetch(`${API}/pluto/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      historique: historique.slice(-12).map(({ role, content }) => ({ role, content })),
      etat,
    }),
    signal,
  });
  if (res.status === 422) throw new Error("La question doit contenir entre 1 et 1 000 caractères.");
  if (!res.ok) throw new Error("L’assistant est momentanément indisponible.");
  return res.json();
}

export async function getFaculties(): Promise<Faculty[]> {
  const res = await fetch(`${API}/faculties`);
  if (!res.ok) throw new Error("API indisponible");
  return res.json();
}
