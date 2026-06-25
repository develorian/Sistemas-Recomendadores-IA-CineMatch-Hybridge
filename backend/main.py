import uvicorn

if __name__ == "__main__":
    # Ejecuta el servidor ASGI uvicorn apuntando a la app de FastAPI
    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, reload=True)