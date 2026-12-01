export default function Home() {
  return (
    <main
      style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        padding: 24,
        fontFamily: "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif",
        background: "#f7faf8",
        color: "#14201c",
      }}
    >
      <div style={{ maxWidth: 560, textAlign: "center" }}>
        <p
          style={{
            margin: "0 0 12px",
            fontSize: 12,
            fontWeight: 600,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            color: "#0e7a5f",
          }}
        >
          Orientation universitaire · Tunisie
        </p>

        <h1 style={{ fontSize: 40, margin: "0 0 14px", letterSpacing: "-0.03em" }}>
          ORIENTn
        </h1>

        <p style={{ fontSize: 16, lineHeight: 1.65, color: "#66706b", margin: "0 0 28px" }}>
          Calcule ton score officiel, explore les filières et trouve les
          établissements qui te correspondent — avec des données vérifiées,
          jamais inventées.
        </p>

        <p style={{ display: "flex", gap: 10, justifyContent: "center", flexWrap: "wrap" }}>
          <a
            href="/chat"
            style={{
              background: "#0e7a5f",
              color: "#fff",
              padding: "12px 20px",
              borderRadius: 999,
              textDecoration: "none",
              fontWeight: 600,
            }}
          >
            Discuter avec ORIENTn
          </a>
          <a
            href="/carte"
            style={{
              border: "1px solid #dfe5e1",
              background: "#fff",
              color: "#29342f",
              padding: "12px 20px",
              borderRadius: 999,
              textDecoration: "none",
              fontWeight: 600,
            }}
          >
            Voir la carte des établissements
          </a>
        </p>
      </div>
    </main>
  );
}
