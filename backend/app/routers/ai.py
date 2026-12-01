from fastapi import APIRouter
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.ai import (
    ItineraryGenerationRequest,
    ItineraryGenerationResponse,
    TravelRecommendationRequest,
    TravelRecommendationResponse
)

from app.services.ai_service import (
    generar_itinerario,
    obtener_estado_ia,
    recomendar_paquetes
)

router = APIRouter(
    prefix="/ai",
    tags=["Inteligencia Artificial"]
)

@router.get("/status")
def estado_ia():
    return obtener_estado_ia()

@router.post(
    "/itineraries/generate",
    response_model=ItineraryGenerationResponse,
    status_code=201
)
def generar_itinerario_endpoint(
    datos: ItineraryGenerationRequest,
    db: Session = Depends(get_db)
):
    try:
        itinerario, modo_generacion = generar_itinerario(
            db,
            datos.quote_id
        )

        return {
            "itinerary_id": itinerario.id,
            "quote_id": itinerario.quote_id,
            "mode": modo_generacion,
            "message": "Itinerario generado correctamente."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )



@router.post(
    "/recommendations",
    response_model=TravelRecommendationResponse,
    status_code=200
)
def obtener_recomendaciones(
    datos: TravelRecommendationRequest,
    db: Session = Depends(get_db)
):
    try:
        return recomendar_paquetes(db, datos)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
