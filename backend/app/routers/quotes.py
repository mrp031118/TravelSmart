
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.quote import Quote
from app.schemas.quote import (
    QuoteCreate,
    QuoteResponse,
    QuoteDetailResponse,
    QuoteStatusUpdate,
    CustomQuotePendingResponse
)

from app.services.quote_service import crear_cotizacion
from app.models.travel_request import TravelRequest
import json
import logging
from urllib.request import Request, urlopen
from app.core.config import settings


router = APIRouter(
    prefix="/quotes",
    tags=["Cotizaciones"]
)

def notificar_n8n_cotizacion_aceptada(cotizacion):
    webhook_url = settings.N8N_WEBHOOK_URL

    if not webhook_url:
        return

    payload = {
        "event": "quote.accepted",
        "quote_id": cotizacion.id,
        "travel_request_id": cotizacion.travel_request_id,
        "status": cotizacion.status
    }

    try:
        request = Request(
            webhook_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(request, timeout=5) as response:
            logging.info(
                "Evento enviado a n8n. HTTP %s",
                response.status
            )

    except Exception as error:
        logging.warning(
            "No se pudo notificar a n8n: %s",
            error
        )
        
# Crear una cotización
@router.post(
    "/",
    response_model=QuoteDetailResponse | CustomQuotePendingResponse,
    status_code=201
)

def crear(datos: QuoteCreate, db: Session = Depends(get_db)):
    try:
        resultado = crear_cotizacion(db, datos)

        # Si requiere cotización personalizada,
        # devolver directamente la respuesta.
        if isinstance(resultado, CustomQuotePendingResponse):
            return resultado

        # Si es una cotización normal, cargar sus conceptos.
        cotizacion = (
            db.query(Quote)
            .options(joinedload(Quote.items))
            .filter(Quote.id == resultado.id)
            .first()
        )

        return cotizacion

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al generar la cotización."
        )

# Listar cotizaciones
@router.get("/", response_model=list[QuoteResponse])
def listar(db: Session = Depends(get_db)):
    return (
        db.query(Quote)
        .order_by(Quote.id.desc())
        .all()
    )


# Consultar una cotización específica
@router.get("/{quote_id}", response_model=QuoteDetailResponse)
def obtener(quote_id: int, db: Session = Depends(get_db)):

    cotizacion = (
        db.query(Quote)
        .options(joinedload(Quote.items))
        .filter(Quote.id == quote_id)
        .first()
    )

    if not cotizacion:
        raise HTTPException(
            status_code=404,
            detail="Cotización no encontrada."
        )

    return cotizacion

# Actualizar estado de una cotización

# Actualizar estado de una cotización
@router.patch("/{quote_id}/status", response_model=QuoteResponse)

def actualizar_estado(
    quote_id: int,
    datos: QuoteStatusUpdate,
    db: Session = Depends(get_db)
):
    cotizacion = (
        db.query(Quote)
        .filter(Quote.id == quote_id)
        .first()
    )

    if not cotizacion:
        raise HTTPException(
            status_code=404,
            detail="Cotización no encontrada."
        )

    solicitud = (
        db.query(TravelRequest)
        .filter(
            TravelRequest.id == cotizacion.travel_request_id
        )
        .first()
    )

    if not solicitud:
        raise HTTPException(
            status_code=404,
            detail="Solicitud de viaje asociada no encontrada."
        )

    # Guardar el estado anterior antes de modificarlo.
    estado_anterior = cotizacion.status

    try:
        cotizacion.status = datos.status

        # Si se acepta la cotización, confirmar la solicitud.
        if datos.status == "accepted":
            solicitud.status = "confirmed"

        # Guardar ambos cambios en una sola transacción.
        db.commit()
        db.refresh(cotizacion)

        # Notificar únicamente cuando cambia por primera vez a accepted.
        if (
            datos.status == "accepted"
            and estado_anterior != "accepted"
        ):
            notificar_n8n_cotizacion_aceptada(cotizacion)

        return cotizacion

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el estado de la cotización."
        )
