import httpx
from .config import get_settings


async def fetch_optimade(query: str, limit: int = 25) -> list[dict]:
    """Fetch structures from OPTIMADE providers using formula search where supported."""
    settings = get_settings()
    results: list[dict] = []
    async with httpx.AsyncClient(timeout=20) as client:
        for endpoint in settings.optimade_endpoint_list:
            try:
                url = f"{endpoint}/structures"
                params = {"page_limit": min(limit, 100), "filter": f'chemical_formula_reduced="{query}"'}
                response = await client.get(url, params=params)
                if response.status_code >= 400:
                    response = await client.get(url, params={"page_limit": min(limit, 100)})
                response.raise_for_status()
                for item in response.json().get("data", []):
                    attrs = item.get("attributes", {})
                    results.append({
                        "source": endpoint,
                        "external_id": item.get("id", ""),
                        "formula": attrs.get("chemical_formula_reduced") or attrs.get("chemical_formula_descriptive") or query,
                        "payload": item,
                    })
                    if len(results) >= limit:
                        return results
            except Exception:
                continue
    return results


def fetch_materials_project(query: str, limit: int = 25) -> list[dict]:
    settings = get_settings()
    if not settings.mp_api_key:
        return []
    try:
        from mp_api.client import MPRester
        with MPRester(settings.mp_api_key) as mpr:
            docs = mpr.materials.summary.search(formula=query, fields=["material_id", "formula_pretty", "band_gap", "density"], num_chunks=1, chunk_size=limit)
        return [{
            "source": "materials_project",
            "external_id": str(d.material_id),
            "formula": d.formula_pretty,
            "payload": d.model_dump() if hasattr(d, "model_dump") else dict(d),
        } for d in docs]
    except Exception:
        return []
