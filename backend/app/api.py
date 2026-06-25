from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.recommender import MovieRecommender
import os

app = FastAPI(
    title = "sistema Recomendador de Películas MVP",
    description = "Backend desacoplado y estructurado bajo requisitos de la guía técnica.",
    version = "1.0.0"
)

# Habilitación de CORS para comunicación agnóstica con el Frontend Local (HTML y JavaScript)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicialización del motor de recomendación apuntando a la carpeta de datos del backend
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")
recommender = MovieRecommender(data_path=DATA_DIR)


@app.get("/api/v1/top")
def get_top_movies(limit: int = 10):
    """Retorna las películas mejor rankeadas según la fórmula de media ponderada de IMDB."""
    results = recommender.get_top_movies(limit=limit)
    return results


@app.get("/api/v1/recommend")
def get_recommendations(title: str, limit: int = 5):
    """Retorna recomendaciones de contenido usando similitud coseno sobre TF-IDF + CountVectorizer."""
    results = recommender.get_content_recommendations(movie_title=title, limit=limit)
    if not results:
        raise HTTPException(
            status_code=404,
            detail=f"Movie '{title}' was not found in the dataset or its ID was discarded."
        )
    return results
    