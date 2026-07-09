from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./materials.db"
    mp_api_key: str | None = None
    optimade_endpoints: str = "https://optimade.materialsproject.org/v1,https://oqmd.org/optimade/v1"
    cors_origins: str = "http://localhost:5173"
    model_path: str = "./pinn_model.pt"

    @property
    def optimade_endpoint_list(self) -> list[str]:
        return [x.strip().rstrip("/") for x in self.optimade_endpoints.split(",") if x.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
