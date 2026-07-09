import numpy as np


def feature_to_recipe(material_class: str, f: np.ndarray) -> tuple[str, dict, dict]:
    f = f.astype(float)
    if material_class == "steel":
        ingredients = {
            "Fe_pct": round(92 + 7 * f[0], 3),
            "C_pct": round(0.02 + 1.8 * f[1], 3),
            "Mn_pct": round(0.1 + 2.0 * f[2], 3),
            "Cr_pct": round(0.0 + 3.0 * f[3], 3),
            "Ni_pct": round(0.0 + 2.5 * f[4], 3),
            "Mo_pct": round(0.0 + 1.0 * f[5], 3),
        }
        processing = {"austenitize_c": round(780 + 180 * f[6], 1), "quench_rate_c_per_s": round(5 + 95 * f[7], 1), "grain_um": round(1 + 80 * f[9], 2)}
        return "Fe-C-Mn-Cr-Ni-Mo", ingredients, processing

    ingredients = {
        "cement_kg_per_m3": round(180 + 320 * f[0], 1),
        "slag_kg_per_m3": round(220 * f[1], 1),
        "fly_ash_kg_per_m3": round(180 * f[2], 1),
        "water_kg_per_m3": round(110 + 130 * f[3], 1),
        "aggregate_kg_per_m3": round(1200 + 700 * f[4], 1),
        "admixture_kg_per_m3": round(0.5 + 12 * f[5], 2),
    }
    processing = {"curing_temp_c": round(15 + 75 * f[6], 1), "curing_days": round(1 + 89 * f[7], 1), "particle_um": round(0.1 + 499.9 * f[9], 2)}
    return "CaO-SiO2-Al2O3-H2O", ingredients, processing
