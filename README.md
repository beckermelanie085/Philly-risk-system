# Philly-risk-system

## PINN-Driven Autonomous Material Discovery MVP

A realistic SaaS starter for AI-assisted material screening. It does **not** replace certified lab validation or ab-initio DFT; it combines open materials data ingestion, a physics-informed neural surrogate, multi-objective candidate optimization, and a web UI for ranking recipes by predicted tensile strength, embodied carbon, and cost.

## Open APIs integrated

- Materials Project API via `mp-api` (`MP_API_KEY` required for most use).
- OPTIMADE-compatible providers via standard REST `/v1/structures`.
- OQMD can be queried through its OPTIMADE/REST endpoints where available.

## Architecture

```txt
backend/
  app/
    main.py
    config.py
    db.py
    models.py
    schemas.py
    materials_api.py
    pinn.py
    optimizer.py
    recipes.py
  tests/
    test_optimizer.py
  requirements.txt
  Dockerfile
frontend/
  src/
    App.jsx
    api.js
    main.jsx
    styles.css
  package.json
  index.html
docker-compose.yml
.env.example
```

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs

## Train a quick demo model

```bash
curl -X POST http://localhost:8000/train/demo
```

## Generate candidates

```bash
curl -X POST http://localhost:8000/candidates/generate \
  -H "Content-Type: application/json" \
  -d '{"material_class":"concrete","n":50,"min_strength_mpa":40,"max_carbon_kgco2e_per_ton":350}'
```

## Production notes

For real deployments, replace demo synthetic labels with verified materials/process/property datasets, add job queues, provenance tracking, model versioning, uncertainty calibration, lab-test feedback loops, and compliance review.
