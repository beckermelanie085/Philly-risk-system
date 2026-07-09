from sqlalchemy import Float, Integer, String, DateTime, JSON, func
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base


class ExternalMaterial(Base):
    __tablename__ = "external_materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(80), index=True)
    external_id: Mapped[str] = mapped_column(String(200), index=True)
    formula: Mapped[str] = mapped_column(String(200), index=True)
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())


class CandidateRecipe(Base):
    __tablename__ = "candidate_recipes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    material_class: Mapped[str] = mapped_column(String(80), index=True)
    formula_hint: Mapped[str] = mapped_column(String(200))
    ingredients: Mapped[dict] = mapped_column(JSON)
    processing: Mapped[dict] = mapped_column(JSON)
    predicted_strength_mpa: Mapped[float] = mapped_column(Float)
    predicted_carbon_kgco2e_per_ton: Mapped[float] = mapped_column(Float)
    predicted_cost_usd_per_ton: Mapped[float] = mapped_column(Float)
    physics_residual: Mapped[float] = mapped_column(Float)
    score: Mapped[float] = mapped_column(Float, index=True)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())
