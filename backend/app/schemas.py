from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    query: str = Field(default="SiO2", description="Formula or chemical system")
    limit: int = Field(default=25, ge=1, le=200)


class CandidateGenerateRequest(BaseModel):
    material_class: str = Field(default="concrete", pattern="^(concrete|steel|ceramic|polymer|composite)$")
    n: int = Field(default=100, ge=1, le=2000)
    min_strength_mpa: float = 40
    max_carbon_kgco2e_per_ton: float = 500
    max_cost_usd_per_ton: float = 5000


class CandidateOut(BaseModel):
    id: int | None = None
    material_class: str
    formula_hint: str
    ingredients: dict
    processing: dict
    predicted_strength_mpa: float
    predicted_carbon_kgco2e_per_ton: float
    predicted_cost_usd_per_ton: float
    physics_residual: float
    score: float

    class Config:
        from_attributes = True
