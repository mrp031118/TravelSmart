
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.itinerary import (
    ItineraryCreate,
    ItineraryResponse
)
from app.services.itinerary_service import (
    crear_itinerario,
    obtener_itinerario,
    listar_itinerarios
)


import json


def formatear_itinerario(itinerario):
    try:
        detalles = json.loads(itinerario.itinerary_details)

    except (json.JSONDecodeError, TypeError):
        detalles = []

        lineas = [
            linea.strip()
            for linea in itinerario.itinerary_details.splitlines()
            if linea.strip()
        ]

        for numero, linea in enumerate(lineas, start=1):
            if ":" in linea:
                titulo, actividad = linea.split(":", 1)
            else:
                titulo = f"Día {numero}"
                actividad = linea

            detalles.append({
                "day": numero,
                "title": titulo.strip(),
                "activities": [actividad.strip()]
            })

    return {
        "id": itinerario.id,
        "travel_request_id": itinerario.travel_request_id,
        "quote_id": itinerario.quote_id,
        "title": itinerario.title,
        "description": itinerario.description,
        "start_date": itinerario.start_date,
        "end_date": itinerario.end_date,
        "total_days": itinerario.total_days,
        "itinerary_details": detalles,
        "status": itinerario.status,
        "created_at": itinerario.created_at
    }


router = APIRouter(
    prefix="/itineraries",
    tags=["Itinerarios"]
)


@router.post(
    "/",
    response_model=ItineraryResponse,
    status_code=201
)
def crear(datos: ItineraryCreate, db: Session = Depends(get_db)):
    try:
        itinerario = crear_itinerario(db, datos)
        return formatear_itinerario(itinerario)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get(
    "/",
    response_model=list[ItineraryResponse]
)
def listar(db: Session = Depends(get_db)):
    itinerarios = listar_itinerarios(db)

    return [
        formatear_itinerario(itinerario)
        for itinerario in itinerarios
    ]


@router.get(
    "/{itinerary_id}",
    response_model=ItineraryResponse
)
def obtener(itinerary_id: int, db: Session = Depends(get_db)):
    itinerario = obtener_itinerario(db, itinerary_id)

    if not itinerario:
        raise HTTPException(
            status_code=404,
            detail="Itinerario no encontrado."
        )

    return formatear_itinerario(itinerario)
