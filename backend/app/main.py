from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import get_settings
from .db import Base, engine, get_db
from .models import ExternalMaterial, CandidateRecipe
from .schemas import IngestRequest, CandidateGenerateRequest, CandidateOut
from .materials_api import fetch_optimade, fetch_materials_project
from .optimizer import generate_candidates
from .pinn import train_demo_model

Base.metadata.create_all(bind=engine)
settings = get_settings()

app = FastAPI(title="PINN Material Discovery API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ingest/open-materials")
async def ingest_open_materials(req: IngestRequest, db: Session = Depends(get_db)):
    mp = fetch_materials_project(req.query, req.limit)
    opt = await fetch_optimade(req.query, req.limit)
    saved = []
    for row in (mp + opt)[:req.limit]:
        rec = ExternalMaterial(**row)
        db.add(rec)
        saved.append(row)
    db.commit()
    return {"count": len(saved), "items": saved}


@app.post("/train/demo")
def train_demo():
    return train_demo_model()


@app.post("/candidates/generate", response_model=list[CandidateOut])
def create_candidates(req: CandidateGenerateRequest, db: Session = Depends(get_db)):
    candidates = generate_candidates(req)
    saved = []
    for c in candidates:
        rec = CandidateRecipe(**c.model_dump(exclude={"id"}))
        db.add(rec)
        db.flush()
        saved.append(CandidateOut.model_validate(rec))
    db.commit()
    return saved


@app.get("/candidates", response_model=list[CandidateOut])
def list_candidates(limit: int = 50, db: Session = Depends(get_db)):
    rows = db.query(CandidateRecipe).order_by(CandidateRecipe.score.desc()).limit(limit).all()
    return rows
