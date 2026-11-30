"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { getFaculties, type Faculty } from "../../lib/api";

const MapView = dynamic(() => import("../../components/MapView"), {
  ssr: false,
  loading: () => <p>Chargement de la carte…</p>,
});

export default function CartePage() {
  const [faculties, setFaculties] = useState<Faculty[]>([]);

  useEffect(() => {
    getFaculties().then(setFaculties).catch(console.error);
  }, []);

  return (
    <main style={{ padding: 24 }}>
      <h1>Carte des établissements</h1>
      <MapView faculties={faculties} />
    </main>
  );
}