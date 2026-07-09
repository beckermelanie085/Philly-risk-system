const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function trainDemo() {
  const r = await fetch(`${API}/train/demo`, { method: "POST" });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function generateCandidates(payload) {
  const r = await fetch(`${API}/candidates/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function ingestOpenMaterials(query) {
  const r = await fetch(`${API}/ingest/open-materials`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, limit: 20 })
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}
