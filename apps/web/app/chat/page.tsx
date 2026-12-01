"use client";

import { useEffect, useRef, useState } from "react";
import { askPluto, type ChatEtat, type ChatLink, type ChatMessage } from "../../lib/api";
import styles from "./chat.module.css";

type Sauvegarde = { messages: ChatMessage[]; etat: ChatEtat };

const CLE = "orientn_chat_v1";
const ANCIENNE_CLE = "pluto_chat_v2";

const SUGGESTIONS = [
  { label: "Calculer mon score", envoi: "calcule mon score" },
  { label: "Explorer les filières", envoi: "Voir les filières" },
  { label: "Facultés à Tunis", envoi: "facultés à Tunis" },
  { label: "Clubs de l’INSAT", envoi: "Clubs de l’INSAT" },
  { label: "Préparer ma rentrée", envoi: "Je veux une feuille de route" },
];

function lienExterne(lien: ChatLink) {
  try {
    return ["http:", "https:"].includes(new URL(lien.url).protocol);
  } catch {
    return false;
  }
}

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [etat, setEtat] = useState<ChatEtat>(null);
  const [question, setQuestion] = useState("");
  const [occupe, setOccupe] = useState(false);
  const [erreur, setErreur] = useState("");
  const [charge, setCharge] = useState(false);

  const finRef = useRef<HTMLDivElement>(null);
  const zoneRef = useRef<HTMLTextAreaElement>(null);
  const requeteRef = useRef<AbortController | null>(null);

  useEffect(() => {
    try {
      const brut = localStorage.getItem(CLE);
      if (brut) {
        const donnees = JSON.parse(brut) as Sauvegarde;
        if (Array.isArray(donnees?.messages)) {
          setMessages(donnees.messages);
          setEtat(donnees.etat ?? null);
        }
        return;
      }

      // Migration depuis l'ancienne version : on garde l'historique, pas l'état.
      const ancien = localStorage.getItem(ANCIENNE_CLE);
      if (ancien) {
        const donnees = JSON.parse(ancien);
        if (Array.isArray(donnees)) {
          setMessages(donnees);
        }
      }
    } catch {
      // stockage illisible : on repart vierge
    } finally {
      setCharge(true);
    }
    return () => requeteRef.current?.abort();
  }, []);

  useEffect(() => {
    if (!charge) return;
    try {
      localStorage.setItem(CLE, JSON.stringify({ messages, etat }));
    } catch {
      // stockage indisponible : la discussion reste en mémoire
    }
    finRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [charge, messages, etat]);

  async function demander(contenu: string, historique: ChatMessage[]) {
    const requete = new AbortController();
    requeteRef.current = requete;
    setErreur("");
    setOccupe(true);

    try {
      const donnees = await askPluto(contenu, historique, etat, requete.signal);
      if (requeteRef.current !== requete) return;
      const liens = donnees.links?.length
        ? donnees.links
        : (donnees.sources ?? []).map((url) => ({ label: url, url }));
      setMessages((liste) => [
        ...liste,
        {
          role: "assistant",
          content: donnees.reponse,
          actions: donnees.actions,
          links: liens.filter(lienExterne),
        },
      ]);
      setEtat(donnees.etat ?? null);
    } catch (e) {
      if (requeteRef.current === requete) {
        setErreur(e instanceof Error && !(e instanceof TypeError)
          ? e.message
          : "Impossible de joindre l’assistant. Réessaie.");
      }
    } finally {
      if (requeteRef.current === requete) {
        requeteRef.current = null;
        setOccupe(false);
      }
    }
  }

  function envoyer(texte?: string) {
    const contenu = (texte ?? question).trim();
    if (!contenu || requeteRef.current) return;
    setQuestion("");
    setMessages((liste) => [...liste, { role: "user", content: contenu }]);
    void demander(contenu, messages);
  }

  function relancer() {
    const dernier = messages.at(-1);
    if (dernier?.role === "user" && erreur && !requeteRef.current) {
      void demander(dernier.content, messages.slice(0, -1));
    }
  }

  function nouvelleDiscussion() {
    requeteRef.current?.abort();
    requeteRef.current = null;
    setOccupe(false);
    setMessages([]);
    setEtat(null);
    setQuestion("");
    setErreur("");
    zoneRef.current?.focus();
  }

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <div className={styles.brand}>
          <span className={styles.brandDot} aria-hidden="true" />
          <span className={styles.title}>ORIENTn</span>
          <span className={styles.badge}>2026</span>
        </div>
        <button className={styles.nouveau} onClick={nouvelleDiscussion}>
          Nouvelle discussion
        </button>
      </header>

      <div className={styles.thread} aria-live="polite">
        <div className={styles.inner}>
          {messages.length === 0 ? (
            <section className={styles.welcome}>
              <p className={styles.kicker}>Orientation universitaire · Tunisie</p>
              <h1 className={styles.welcomeTitle}>
                Bonjour, je suis ORIENTn.
              </h1>
              <p className={styles.welcomeText}>
                Calcule ton score du bac tunisien, compare les filières,
                découvre la vie des campus et prépare ta rentrée.
              </p>

              <div className={styles.suggestions}>
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion.label}
                    className={styles.chip}
                    onClick={() => void envoyer(suggestion.envoi)}
                  >
                    {suggestion.label}
                  </button>
                ))}
              </div>

            </section>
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
                  <div dir="auto">{message.content}</div>
                  {message.role === "assistant" && Boolean(message.links?.length) && (
                    <ul className={styles.sources} aria-label="Sources et liens du campus">
                      {message.links?.filter(lienExterne).map((lien) => (
                        <li key={lien.url + lien.label}>
                          <a href={lien.url} target="_blank" rel="noreferrer">{lien.label} ↗</a>
                        </li>
                      ))}
                    </ul>
                  )}
                  {message.role === "assistant" && index === messages.length - 1 && Boolean(message.actions?.length) && (
                    <div className={styles.actions} aria-label="Choix proposés">
                      {message.actions?.map(({ label, message }) => (
                        <button className={styles.chip} key={message} type="button" disabled={occupe} onClick={() => envoyer(message)}>
                          {label}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}

          {occupe && (
            <div className={styles.row}>
              <div className={styles.loading} aria-label="ORIENTn réfléchit">
                <span className={styles.dot} />
                <span className={styles.dot} />
                <span className={styles.dot} />
              </div>
            </div>
          )}
          <div ref={finRef} className={styles.end} />
        </div>
      </div>

      {erreur && (
        <div className={styles.error} role="alert">
          <span>{erreur}</span>
          <button className={styles.retry} onClick={() => void relancer()}>
            Réessayer
          </button>
        </div>
      )}

      <div className={styles.composerWrap}>
        <div className={styles.composer}>
          <textarea
            ref={zoneRef}
            className={styles.textarea}
            value={question}
            placeholder="Écris ta question, par exemple : calcule mon score"
            aria-label="Ta question pour ORIENTn"
            maxLength={1000}
            rows={1}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault();
                void envoyer();
              }
            }}
          />
          <div className={styles.bottom}>
            <span className={styles.hint}>
              Entrée pour envoyer · Maj+Entrée pour une nouvelle ligne
            </span>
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
