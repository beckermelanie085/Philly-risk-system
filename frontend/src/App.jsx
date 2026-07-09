import React, { useState } from "react";
import { FlaskConical, Play, Database } from "lucide-react";
import { generateCandidates, ingestOpenMaterials, trainDemo } from "./api.js";

export default function App() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("");
  const [form, setForm] = useState({
    material_class: "concrete",
    n: 25,
    min_strength_mpa: 40,
    max_carbon_kgco2e_per_ton: 350,
    max_cost_usd_per_ton: 1200
  });

  async function runTrain() {
    setStatus("Training demo PINN surrogate...");
    const result = await trainDemo();
    setStatus(`Trained. Loss: ${result.loss.toFixed(2)}`);
  }

  async function runGenerate() {
    setStatus("Generating and screening candidates...");
    const result = await generateCandidates({
      ...form,
      n: Number(form.n),
      min_strength_mpa: Number(form.min_strength_mpa),
      max_carbon_kgco2e_per_ton: Number(form.max_carbon_kgco2e_per_ton),
      max_cost_usd_per_ton: Number(form.max_cost_usd_per_ton)
    });
    setRows(result);
    setStatus(`Generated ${result.length} candidates.`);
  }

  async function runIngest() {
    setStatus("Ingesting open materials data...");
    const result = await ingestOpenMaterials(form.material_class === "steel" ? "Fe" : "SiO2");
    setStatus(`Ingested ${result.count} external records.`);
  }

  return (
    <main>
      <section className="hero">
        <FlaskConical size={42} />
        <h1>PINN Material Discovery</h1>
        <p>Generate candidate recipes, screen predicted strength/carbon/cost, and store ranked outputs for validation.</p>
      </section>

      <section className="panel">
        <label>Material class
          <select value={form.material_class} onChange={e => setForm({ ...form, material_class: e.target.value })}>
            <option value="concrete">Low-carbon concrete</option>
            <option value="steel">High-yield steel</option>
            <option value="composite">Composite</option>
            <option value="ceramic">Ceramic</option>
            <option value="polymer">Polymer</option>
          </select>
        </label>
        {["n", "min_strength_mpa", "max_carbon_kgco2e_per_ton", "max_cost_usd_per_ton"].map(k => (
          <label key={k}>{k.replaceAll("_", " ")}
            <input value={form[k]} onChange={e => setForm({ ...form, [k]: e.target.value })} />
          </label>
        ))}
        <div className="actions">
          <button onClick={runTrain}><Play size={16}/> Train demo</button>
          <button onClick={runIngest}><Database size={16}/> Ingest open data</button>
          <button onClick={runGenerate}><FlaskConical size={16}/> Generate</button>
        </div>
        <p className="status">{status}</p>
      </section>

      <section className="grid">
        {rows.map(r => (
          <article key={r.id ?? r.score} className="card">
            <h3>{r.formula_hint}</h3>
            <p className="score">Score {r.score.toFixed(3)}</p>
            <div className="metrics">
              <span>{r.predicted_strength_mpa} MPa</span>
              <span>{r.predicted_carbon_kgco2e_per_ton} kgCO₂e/t</span>
              <span>${r.predicted_cost_usd_per_ton}/t</span>
            </div>
            <h4>Recipe</h4>
            <pre>{JSON.stringify(r.ingredients, null, 2)}</pre>
            <h4>Processing</h4>
            <pre>{JSON.stringify(r.processing, null, 2)}</pre>
          </article>
        ))}
      </section>
    </main>
  );
}
