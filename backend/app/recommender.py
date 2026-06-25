import pandas as pd
import numpy as np
import scipy.sparse
from ast import literal_eval
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.preprocessing import normalize


class MovieRecommender:
    """
    Motor central de recomendación de películas.
    Implementa dos estrategias según la guía del curso:
      1. Recomendador simple: ranking por fórmula IMDB de media ponderada.
      2. Recomendador basado en contenido: similitud coseno sobre una matriz
         híbrida (TF-IDF de sinopsis + CountVectorizer de keywords/géneros).
    Solo requiere movies_metadata.csv y keywords.csv.
    """

    def __init__(self, data_path: str):
        # 1. Carga de los dos conjuntos de datos disponibles
        self.movies = pd.read_csv(f"{data_path}/movies_metadata.csv", low_memory=False)
        keywords = pd.read_csv(f"{data_path}/keywords.csv")

        # 2. Eliminación de IDs corruptos (página 16 del documento guía)
        problematic_ids = [19730, 29503, 35587, 35803]
        self.movies = self.movies.drop(
            self.movies[self.movies['id'].isin([str(i) for i in problematic_ids])].index,
            errors='ignore'
        )

        # 3. Homologación de tipos para el merge
        self.movies['id'] = pd.to_numeric(self.movies['id'], errors='coerce')
        self.movies = self.movies.dropna(subset=['id'])
        self.movies['id'] = self.movies['id'].astype(int)
        keywords['id'] = keywords['id'].astype(int)

        # 4. Fusión con keywords y reset de índice para mapeo estable
        self.movies = self.movies.merge(keywords, on='id').reset_index(drop=True)

        # 5. Preprocesamiento estadístico y de contenido
        self._prepare_base_metrics()
        self._parse_and_clean_metadata()
        self._build_content_matrix()

    def _prepare_base_metrics(self):
        """Calcula C y m para la fórmula de media ponderada de IMDB (página 8)."""
        self.movies['vote_count'] = pd.to_numeric(self.movies['vote_count'], errors='coerce').fillna(0)
        self.movies['vote_average'] = pd.to_numeric(self.movies['vote_average'], errors='coerce').fillna(0)

        # C = media global de calificaciones en todo el catálogo
        self.C = self.movies['vote_average'].mean()
        # m = percentil 90 del conteo de votos (umbral de corte mínimo)
        self.m = self.movies['vote_count'].quantile(0.90)

    def _parse_and_clean_metadata(self):
        """
        Convierte las columnas serializadas (JSON strings) a listas Python,
        extrae keywords y géneros, y construye la 'soup' estructurada.
        """
        # Deserializar columnas que contienen listas serializadas como string
        for feature in ['keywords', 'genres']:
            self.movies[feature] = self.movies[feature].fillna('[]').apply(literal_eval)

        def get_top3_names(data_list):
            """Extrae hasta 3 nombres del campo serializado."""
            if isinstance(data_list, list):
                names = [item.get('name', '') for item in data_list if isinstance(item, dict)]
                return names[:3]
            return []

        def clean_token(element):
            """Elimina espacios y convierte a minúsculas para aislar tokens únicos."""
            if isinstance(element, list):
                return [str.lower(i.replace(" ", "")) for i in element if i]
            elif isinstance(element, str):
                return str.lower(element.replace(" ", ""))
            return ''

        # Extraer top 3 de keywords y géneros
        for feature in ['keywords', 'genres']:
            self.movies[feature] = self.movies[feature].apply(get_top3_names)
            self.movies[feature] = self.movies[feature].apply(clean_token)

        # Construir la soup estructurada: keywords + géneros concatenados
        def create_soup(row):
            return ' '.join(row['keywords']) + ' ' + ' '.join(row['genres'])

        self.movies['soup'] = self.movies.apply(create_soup, axis=1).fillna('')

    def _build_content_matrix(self):
        """
        Construye la matriz normalizada de representación híbrida combinando:
          - Matriz A: TF-IDF sobre 'overview' (semántica narrativa de la trama)
          - Matriz B: CountVectorizer sobre 'soup' (keywords + géneros estructurados)
          - Matriz combinada: scipy.sparse.hstack([A, B]) normalizada a norma L2

        NO se pre-calcula la matriz de similitud completa (sería ~16 GB para 46K películas).
        En cambio, se almacena la matriz normalizada y la similitud se calcula por fila
        en cada petición: sim(q) = combined_norm[idx] · combined_norm.T → vector de scores.
        """
        # Matriz A: representación semántica narrativa via TF-IDF sobre sinopsis
        tfidf = TfidfVectorizer(stop_words='english')
        self.movies['overview'] = self.movies['overview'].fillna('')
        tfidf_matrix = tfidf.fit_transform(self.movies['overview'])

        # Matriz B: representación estructurada via CountVectorizer sobre soup
        count_vec = CountVectorizer(stop_words='english')
        count_matrix = count_vec.fit_transform(self.movies['soup'])

        # Matriz combinada: apila horizontalmente ambas representaciones
        combined = scipy.sparse.hstack([tfidf_matrix, count_matrix])

        # Normalización L2: necesaria para que el producto punto sea equivalente
        # a la similitud coseno sin necesitar materializar la matriz NxN completa
        self.combined_norm = normalize(combined, norm='l2')

        # Índice inverso: título en minúsculas → posición en el DataFrame
        self.indices = pd.Series(
            self.movies.index,
            index=self.movies['title'].str.lower()
        ).drop_duplicates()

    def get_top_movies(self, limit: int = 10):
        """
        Implementa la fórmula de media ponderada de IMDB (página 8 del documento):
            score = (v / (v + m)) * R + (m / (v + m)) * C
        donde v = votos de la película, R = calificación promedio,
        m = umbral mínimo de votos, C = media global de calificaciones.
        """
        qualified = self.movies[self.movies['vote_count'] >= self.m].copy()

        def weighted_rating(x, m=self.m, C=self.C):
            v = x['vote_count']
            R = x['vote_average']
            # Ecuación IMDB: balancea calificación individual vs. media global
            return (v / (v + m) * R) + (m / (v + m) * C)

        qualified['score'] = qualified.apply(weighted_rating, axis=1)
        top_results = qualified.sort_values('score', ascending=False).head(limit)
        return top_results[['id', 'title', 'vote_average', 'overview']].to_dict(orient='records')

    def get_content_recommendations(self, movie_title: str, limit: int = 5):
        """
        Retorna las películas más similares a la consultada calculando la similitud
        coseno entre la película objetivo y todo el catálogo mediante producto punto
        sobre la matriz normalizada (evita materializar la matriz NxN completa).
        """
        title_lower = movie_title.lower()

        # Verificar existencia del título en el índice inverso
        if title_lower not in self.indices:
            return []

        idx = self.indices[title_lower]
        # Resolver duplicados tomando el primero encontrado
        if not isinstance(idx, (int, np.integer)):
            idx = int(idx.iloc[0])

        # Similitud coseno para la película objetivo vs. todo el catálogo
        # combined_norm[idx] es un vector fila → producto punto con todas las filas
        query_vec = self.combined_norm[idx]
        sim_scores_array = (query_vec * self.combined_norm.T).toarray().flatten()

        # Construir lista de (índice, score), ordenar descendente y excluir la película misma
        sim_scores = list(enumerate(sim_scores_array))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:limit + 1]

        movie_indices = [i[0] for i in sim_scores]
        return self.movies.iloc[movie_indices][['id', 'title', 'vote_average', 'overview']].to_dict(orient='records')
