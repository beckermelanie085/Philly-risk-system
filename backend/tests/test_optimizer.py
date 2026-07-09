from app.optimizer import generate_candidates
from app.schemas import CandidateGenerateRequest


def test_generate_candidates():
    req = CandidateGenerateRequest(n=3, min_strength_mpa=20, max_carbon_kgco2e_per_ton=1000)
    out = generate_candidates(req)
    assert len(out) == 3
    assert out[0].ingredients
