
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine
from app.core.config import settings
from app.routers import destinations
from app.routers import packages
from app.routers import activities
from app.routers import travel_requests
from app.routers import quotes
from app.routers import conversations
from app.routers import itineraries
from app.routers import ai
from app.routers import customers
from fastapi.middleware.cors import CORSMiddleware
from app.routers import iot

# Crear la aplicación FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Registrar los routers de la aplicación
app.include_router(
    destinations.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    packages.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    activities.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    travel_requests.router,
    prefix=settings.API_PREFIX
)

app.include_router(quotes.router, prefix=settings.API_PREFIX)

app.include_router(conversations.router, prefix=settings.API_PREFIX)

app.include_router(itineraries.router, prefix=settings.API_PREFIX)

app.include_router(ai.router, prefix=settings.API_PREFIX)

app.include_router(
    customers.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    iot.router,
    prefix=settings.API_PREFIX
)

@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a TravelSmart AI",
        "estado": "Backend funcionando correctamente"
    }


@app.get("/api/health")
def verificar_estado():
    return {
        "status": "ok",
        "servicio": "TravelSmart AI API",
        "mensaje": "El servidor está operativo"
    }


@app.get("/api/db-check")
def verificar_base_datos():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "connected",
            "mensaje": "Conexión con PostgreSQL exitosa"
        }

    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "database": "disconnected",
                "mensaje": "No se pudo conectar con PostgreSQL"
            }
        )
