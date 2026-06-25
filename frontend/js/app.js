// Configuración global del endpoint del Servidor Local o de Producción
const API_BASE_URL = 'http://localhost:8000/api/v1';

// Elementos del DOM del Frontend
const moviesGrid = document.getElementById('moviesGrid');
const movieInput = document.getElementById('movieInput');
const btnRecommend = document.getElementById('btnRecommend');
const sectionTitle = document.getElementById('sectionTitle');

// Cargar el Top general al iniciar la vista de la aplicación
document.addEventListener('DOMContentLoaded', fetchTopMovies);

async function fetchTopMovies() {
    try {
        const response = await fetch(`${API_BASE_URL}/top?limit=9`);
        const movies = await response.json();
        renderMovies(movies);
    } catch (error) {
        console.error('Error al conectar con la API:', error);
    }
}

// Escuchar peticiones del cliente basadas en el contenido
btnRecommend.addEventListener('click', async () => {
    const title = movieInput.value.trim();
    if (!title) return;

    try {
        sectionTitle.textContent = `Películas similares a: "${title}"`;
        moviesGrid.innerHTML = '<p style="color: #64748b;">Procesando recomendaciones de IA...</p>';
        
        const response = await fetch(`${API_BASE_URL}/recommend?title=${encodeURIComponent(title)}&limit=6`);
        if (!response.ok) throw new Error('No encontrado');
        
        const movies = await response.json();
        renderMovies(movies);
    } catch (error) {
        sectionTitle.textContent = 'Sin resultados';
        moviesGrid.innerHTML = '<p style="color: #ef4444;">No encontramos recomendaciones para esa película. Prueba con otra.</p>';
    }
});

// Función pura de Renderizado UI
function renderMovies(movies) {
    moviesGrid.innerHTML = '';
    movies.forEach(movie => {
        const card = document.createElement('div');
        card.className = 'movie-card';
        card.innerHTML = `
            <h3>${movie.title}</h3>
            <div class="movie-rating">★ ${movie.vote_average.toFixed(1)}</div>
            <p>${movie.overview || 'Sin descripción disponible.'}</p>
        `;
        moviesGrid.appendChild(card);
    });
}
