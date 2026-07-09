from __future__ import annotations
import math
import numpy as np
import torch
from torch import nn
from .config import get_settings

FEATURES = [
    "cement_or_fe", "slag_or_c", "flyash_or_mn", "water_or_cr", "aggregate_or_ni",
    "admixture_or_mo", "curing_temp_c", "curing_days_or_quench_rate", "density", "grain_or_particle_um"
]


class PINNSurrogate(nn.Module):
    def __init__(self, input_dim: int = len(FEATURES)):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 96), nn.SiLU(),
            nn.Linear(96, 96), nn.SiLU(),
            nn.Linear(96, 64), nn.SiLU(),
            nn.Linear(64, 3),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def physics_residual(x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """Soft constraints: positive outputs, lower water/cement improves concrete strength, density contribution bounded."""
    strength, carbon, cost = y[:, 0], y[:, 1], y[:, 2]
    positivity = torch.relu(-strength).mean() + torch.relu(-carbon).mean() + torch.relu(-cost).mean()
    wc_ratio = x[:, 3] / torch.clamp(x[:, 0], min=1e-3)
    concrete_rule = torch.relu((wc_ratio - 0.65) * 25 - strength / 10).mean()
    density_rule = torch.relu(torch.abs(x[:, 8] - 2.4) - 6.0).mean()
    return positivity + concrete_rule + 0.1 * density_rule


def synthesize_training_data(n: int = 2500, seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, 1, size=(n, len(FEATURES))).astype("float32")
    x[:, 6] = rng.uniform(15, 90, n) / 100
    x[:, 7] = rng.uniform(1, 90, n) / 100
    x[:, 8] = rng.uniform(1.8, 8.0, n) / 10
    x[:, 9] = rng.uniform(0.1, 500, n) / 500

    binder = x[:, 0] + 0.8 * x[:, 1] + 0.55 * x[:, 2]
    water_ratio = x[:, 3] / np.maximum(x[:, 0], 0.05)
    strength = 25 + 120 * binder - 55 * water_ratio + 8 * np.log1p(100 * x[:, 7]) - 15 * x[:, 9]
    carbon = 80 + 760 * x[:, 0] + 140 * x[:, 1] + 60 * x[:, 2] + 25 * x[:, 6]
    cost = 40 + 110 * x[:, 0] + 70 * x[:, 1] + 45 * x[:, 2] + 250 * x[:, 5] + 10 * x[:, 8]
    y = np.stack([strength, carbon, cost], axis=1).astype("float32")
    y += rng.normal(0, [5, 20, 10], size=y.shape).astype("float32")
    return x, y


def train_demo_model(epochs: int = 350) -> dict:
    model = PINNSurrogate()
    x_np, y_np = synthesize_training_data()
    x = torch.tensor(x_np)
    y = torch.tensor(y_np)
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
    mse = nn.MSELoss()

    for epoch in range(epochs):
        pred = model(x)
        loss = mse(pred, y) + 4.0 * physics_residual(x, pred)
        opt.zero_grad()
        loss.backward()
        opt.step()

    torch.save(model.state_dict(), get_settings().model_path)
    return {"epochs": epochs, "loss": float(loss.detach())}


def load_model() -> PINNSurrogate:
    model = PINNSurrogate()
    path = get_settings().model_path
    try:
        model.load_state_dict(torch.load(path, map_location="cpu"))
    except Exception:
        train_demo_model(epochs=80)
        model.load_state_dict(torch.load(path, map_location="cpu"))
    model.eval()
    return model


def predict(model: PINNSurrogate, features: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = torch.tensor(features.astype("float32"))
    with torch.no_grad():
        y = model(x)
        res = torch.stack([physics_residual(x[i:i+1], y[i:i+1]) for i in range(len(x))])
    return y.numpy(), res.numpy().reshape(-1)
