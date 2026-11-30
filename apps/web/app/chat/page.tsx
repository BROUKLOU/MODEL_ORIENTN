"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./chat.module.css";

type Message = { role: "user" | "assistant"; content: string };

const CLE = "pluto_chat_v2";

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [occupe, setOccupé] = useState(false);
  const [erreur, setErreur] = useState("");

  const finRef = useRef<HTMLDivElement>(null);
  const zoneRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    try {
      const brut = localStorage.getItem(CLE);
      if (brut) {
        const donnees = JSON.parse(brut);
        if (Array.isArray(donnees)) setMessages(donnees);
      }
    } catch {
      // stockage illisible : on repart vierge
    }
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(CLE, JSON.stringify(messages));
    } catch {
      // stockage indisponible : la discussion reste en mémoire
    }
    finRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function envoyer() {
    const contenu = question.trim();
    if (!contenu || occupe) return;

    const historique = messages.map((m) => ({
      role: m.role,
      content: m.content,
    }));

    setQuestion("");
    setErreur("");
    setMessages((liste) => [...liste, { role: "user", content: contenu }]);
    setOccupé(true);

    try {
      const res = await fetch("http://localhost:8000/pluto/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: contenu, historique }),
      });
      if (!res.ok) throw new Error("API indisponible");
      const donnees = await res.json();
      setMessages((liste) => [
        ...liste,
        { role: "assistant", content: donnees.reponse ?? "" },
      ]);
    } catch (e) {
      setErreur(e instanceof Error ? e.message : "Erreur inconnue");
    } finally {
      setOccupé(false);
    }
  }

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <span className={styles.title}>Pluto</span>
        <button
          className={styles.nouveau}
          onClick={() => {
            setMessages([]);
            setQuestion("");
            setErreur("");
            zoneRef.current?.focus();
          }}
        >
          Nouvelle discussion
        </button>
      </header>

      <div className={styles.thread}>
        <div className={styles.inner}>
          {messages.length === 0 ? (
            <div className={styles.welcome}>
              <h1 className={styles.welcomeTitle}>Bonjour, je suis Pluto</h1>
              <p className={styles.welcomeText}>
                Je t’aide à choisir une filière après le bac en Tunisie.
                Pose ta question, on avance ensemble.
              </p>
            </div>
          ) : (
            messages.map((message, index) => (
              <div
                key={index}
                className={`${styles.row} ${
                  message.role === "user" ? styles.rowUser : ""
                }`}
              >
                <div
                  className={
                    message.role === "user" ? styles.user : styles.assistant
                  }
                >
                  {message.content}
                </div>
              </div>
            ))
          )}

          {occupe && (
            <div className={styles.row}>
              <div className={styles.loading}>
                <span className={styles.dot} />
                <span className={styles.dot} />
                <span className={styles.dot} />
              </div>
            </div>
          )}
          <div ref={finRef} className={styles.end} />
        </div>
      </div>

      {erreur && <div className={styles.error}>{erreur}</div>}

      <div className={styles.composerWrap}>
        <div className={styles.composer}>
          <textarea
            ref={zoneRef}
            className={styles.textarea}
            value={question}
            placeholder="Pose ta question…"
            rows={2}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                void envoyer();
              }
            }}
          />
          <div className={styles.bottom}>
            <span className={styles.hint}>Entrée pour envoyer</span>
            <button
              className={styles.send}
              disabled={!question.trim() || occupe}
              onClick={() => void envoyer()}
              aria-label="Envoyer"
            >
              ↑
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
