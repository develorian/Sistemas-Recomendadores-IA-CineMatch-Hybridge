# 🎬 CineMatch

Sistema Recomendador de Películas IMDB — MVP para Hybridge IA

## Descripción

CineMatch es una aplicación web que recomienda películas utilizando dos estrategias de inteligencia artificial:

1. **Ranking IMDB Ponderado** — Fórmula de media ponderada que balancea calificación individual con la media global, filtrando películas con votos mínimos.
2. **Recomendación por Contenido** — Similitud coseno sobre una matriz híbrida combinando TF-IDF (sinopsis narrativa) + CountVectorizer (keywords y géneros estructurados).

## Características

- Catálogo de ~45,500 películas de IMDB
- Motor ML con scikit-learn (TF-IDF + cosine similarity)
- API REST con FastAPI
- Frontend minimalista con tema dark
- Dockerizado para producción
- CI/CD con GitHub Actions → Dokploy

## Arquitectura

```
┌─────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│    Frontend      │────▶│   API (FastAPI)  │────▶│  MovieRecommender│
│  HTML/JS/CSS     │     │   Puerto 8000    │     │  (scikit-learn)  │
└─────────────────┘     └─────────────────┘     └──────────────────┘
                                                          │
                                                    ┌─────▼─────┐
                                                    │  CSV Data  │
                                                    │  ~45K films│
                                                    └───────────┘
```

## Requisitos Previos

- Python 3.11+
- pip
- Docker (opcional, para producción)

## Instalación Local

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/Recomendadores.git
cd Recomendadores
```

### 2. Configurar el backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Ejecutar el servidor
```bash
python main.py
```

El servidor estará disponible en `http://localhost:8000`

### 4. Abrir el frontend
Abrir `frontend/index.html` en el navegador.

## Docker

```bash
cd backend
docker build -t cinematch .
docker run -p 8000:8000 cinematch
```

## API Endpoints

### Top Películas
```
GET /api/v1/top?limit=10
```
Retorna las películas mejor rankeadas según la fórmula de media ponderada de IMDB:
```
Score = (v / (v + m)) * R + (m / (v + m)) * C
```
Donde:
- `v` = número de votos de la película
- `R` = calificación promedio de la película
- `m` = umbral mínimo de votos (percentil 90)
- `C` = media global de calificaciones

**Parámetros:**
| Param | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| limit | int | 10 | Número de películas a retornar |

**Respuesta:**
```json
[
  {
    "id": 278,
    "title": "The Shawshank Redemption",
    "vote_average": 8.5,
    "overview": "Framed in the 1940s..."
  }
]
```

### Recomendaciones por Contenido
```
GET /api/v1/recommend?title=Toy Story&limit=5
```
Retorna películas similares calculando similitud coseno sobre una matriz híbrida:
- **Matriz A:** TF-IDF sobre sinopsis (semántica narrativa)
- **Matriz B:** CountVectorizer sobre keywords + géneros (metadata estructurada)

**Parámetros:**
| Param | Tipo | Default | Descripción |
|-------|------|---------|-------------|
| title | string | requerido | Título de la película (búsqueda case-insensitive) |
| limit | int | 5 | Número de recomendaciones |

**Respuesta:**
```json
[
  {
    "id": 10299,
    "title": "Toy Story 3",
    "vote_average": 7.7,
    "overview": "La vida de Woody..."
  }
]
```

## Estructura del Proyecto

```
Recomendadores/
├── .github/workflows/deploy.yml   # CI/CD Dokploy
├── backend/
│   ├── app/
│   │   ├── api.py                 # Endpoints FastAPI
│   │   └── recommender.py         # Motor ML
│   ├── data/
│   │   ├── movies_metadata.csv    # Metadatos IMDB
│   │   └── keywords.csv           # Palabras clave
│   ├── Dockerfile
│   ├── main.py                    # Entrada servidor
│   └── requirements.txt
├── frontend/
│   ├── css/styles.css
│   ├── js/app.js
│   └── index.html
├── notebooks/
│   └── 1.0-research-models.ipynb  # Experimentación ML
├── AGENTS.md
└── README.md
```

## Tecnologías

| Componente | Tecnología |
|------------|------------|
| Backend | Python 3.11, FastAPI, uvicorn |
| ML/Data | scikit-learn, pandas, numpy, scipy |
| Frontend | HTML5, CSS3, JavaScript ES6 |
| Container | Docker (python:3.11-slim) |
| CI/CD | GitHub Actions, Dokploy |
| Datos | IMDB Dataset (~45,500 películas) |

## Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `PORT` | Puerto del servidor | 8000 |

## Contribuir

1. Fork el repositorio
2. Crear branch (`git checkout -b feature/nueva-funcionalidad`)
3. Commit (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push (`git push origin feature/nueva-funcionalidad`)
5. Abrir Pull Request

## Licencia

MIT License

## Contacto

**Hybridge IA** — Proyecto de Recomendadores
