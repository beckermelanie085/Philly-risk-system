from __future__ import annotations
import numpy as np
from .pinn import load_model, predict
from .recipes import feature_to_recipe
from .schemas import CandidateOut, CandidateGenerateRequest


def generate_candidates(req: CandidateGenerateRequest) -> list[CandidateOut]:
    rng = np.random.default_rng()
    model = load_model()
    batch = max(req.n * 30, 1000)
    features = rng.uniform(0, 1, size=(batch, 10)).astype("float32")

    if req.material_class == "concrete":
        features[:, 0] = rng.uniform(0.25, 0.95, batch)  # cement/binder
        features[:, 3] = rng.uniform(0.15, 0.55, batch)  # water
        features[:, 7] = rng.uniform(0.15, 1.0, batch)   # curing days scaled
        features[:, 8] = rng.uniform(0.18, 0.28, batch)  # density scaled

    y, residual = predict(model, features)
    strength, carbon, cost = y[:, 0], y[:, 1], y[:, 2]

    ok = (strength >= req.min_strength_mpa) & (carbon <= req.max_carbon_kgco2e_per_ton) & (cost <= req.max_cost_usd_per_ton)
    idx = np.where(ok)[0]
    if len(idx) == 0:
        idx = np.arange(batch)

    s_norm = strength[idx] / max(req.min_strength_mpa, 1)
    c_norm = carbon[idx] / max(req.max_carbon_kgco2e_per_ton, 1)
    cost_norm = cost[idx] / max(req.max_cost_usd_per_ton, 1)
    score = 1.8 * s_norm - 1.2 * c_norm - 0.8 * cost_norm - 0.5 * residual[idx]
    order = idx[np.argsort(score)[::-1]][:req.n]

    out: list[CandidateOut] = []
    for i in order:
        formula, ingredients, processing = feature_to_recipe(req.material_class, features[i])
        out.append(CandidateOut(
            material_class=req.material_class,
            formula_hint=formula,
            ingredients=ingredients,
            processing=processing,
            predicted_strength_mpa=round(float(strength[i]), 3),
            predicted_carbon_kgco2e_per_ton=round(float(carbon[i]), 3),
            predicted_cost_usd_per_ton=round(float(cost[i]), 3),
            physics_residual=round(float(residual[i]), 6),
            score=round(float(score[np.where(order == i)[0][0]]) if False else float(1.8*(strength[i]/max(req.min_strength_mpa,1))-1.2*(carbon[i]/max(req.max_carbon_kgco2e_per_ton,1))-0.8*(cost[i]/max(req.max_cost_usd_per_ton,1))-0.5*residual[i]), 6),
        ))
    return out
