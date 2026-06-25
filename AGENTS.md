# AGENTS.md - Contexto del Proyecto CineMatch

## Descripción General
Sistema recomendador de películas IMDB construido como MVP para Hybridge IA.
Combina un ranking ponderado (fórmula IMDB) con recomendaciones basadas en contenido
(TF-IDF + CountVectorizer + similitud coseno).

## Arquitectura
```
Frontend (HTML/JS/CSS) → API (FastAPI) → Motor ML (scikit-learn) → Datos (CSV)
```

## Estructura de Directorios
- `backend/app/api.py` - Endpoints REST (FastAPI)
- `backend/app/recommender.py` - Motor de recomendación (MovieRecommender)
- `backend/data/` - CSVs de IMDB (~45K películas)
- `backend/main.py` - Entrada del servidor (uvicorn, puerto 8000)
- `frontend/` - SPA vanilla HTML/CSS/JS
- `notebooks/` - Experimentación ML

## Tecnologías
- Python 3.11, FastAPI, scikit-learn, pandas, scipy
- Docker (python:3.11-slim)
- GitHub Actions → Dokploy

## Endpoints de la API
- `GET /api/v1/top?limit=N` - Top películas por fórmula IMDB ponderada
- `GET /api/v1/recommend?title=X&limit=N` - Recomendaciones por similitud de contenido

## Convenciones de Código
- Backend: Python con type hints, docstrings en español
- Frontend: Vanilla JS ES6, async/await, sin frameworks
- Datos: CSVs de IMDB, IDs corruptos filtrados [19730, 29503, 35587, 35803]

## Comandos Útiles
```bash
# Backend local
cd backend && python main.py

# Docker
cd backend && docker build -t cinematch . && docker run -p 8000:8000 cinematch

# Linter
flake8 backend/app --count --select=E9,F63,F7,F82
```

## Notas Importantes
- CORS abierto (`*`) - solo para desarrollo/MVP
- No se pre-calcula matriz NxN de similitud (~16GB) - se calcula por request
- El notebook tiene un bug conocido en la fórmula de weighted_rating
- `API_BASE_URL` en app.js está hardcodeada a localhost:8000
