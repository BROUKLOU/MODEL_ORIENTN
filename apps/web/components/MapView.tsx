"use client";

import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import type { Faculty } from "../lib/api";

const pinIcon = L.icon({
  iconUrl: "/pin.svg",
  iconSize: [32, 42],
  iconAnchor: [16, 42],
  popupAnchor: [0, -38],
});

export default function MapView({ faculties }: { faculties: Faculty[] }) {
  const points = faculties
    .map((f) => ({
      ...f,
      lat: Number(f.lat),
      lon: Number(f.lon),
    }))
    .filter((f) => Number.isFinite(f.lat) && Number.isFinite(f.lon));

  const centre: [number, number] = [34.0, 9.0];

  return (
    <MapContainer
      center={centre}
      zoom={6}
      style={{ height: "70vh", width: "100%" }}
    >
      <TileLayer
        attribution="© OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {points.map((f, i) => (
        <Marker
          key={i}
          position={[f.lat, f.lon] as [number, number]}
          icon={pinIcon}
        >
          <Popup>
            <b>{f.nom}</b>
            <br />
            {f.universite}
            <br />
            {f.gouvernorat}
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}