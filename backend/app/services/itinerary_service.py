
import json

from sqlalchemy.orm import Session

from app.models.itineraries import Itinerary
from app.models.travel_request import TravelRequest
from app.models.quote import Quote
from app.schemas.itinerary import ItineraryCreate



def crear_itinerario(db: Session, datos: ItineraryCreate):
    solicitud = (
        db.query(TravelRequest)
        .filter(TravelRequest.id == datos.travel_request_id)
        .first()
    )

    if not solicitud:
        raise ValueError("La solicitud de viaje no existe.")

    # Validar la cotización, si fue proporcionada
    if datos.quote_id is not None:
        cotizacion = (
            db.query(Quote)
            .filter(Quote.id == datos.quote_id)
            .first()
        )

        if not cotizacion:
            raise ValueError("La cotización no existe.")

        if cotizacion.travel_request_id != solicitud.id:
            raise ValueError(
                "La cotización no pertenece a la solicitud de viaje."
            )

    # Validar fechas
    if (
        solicitud.travel_date
        and solicitud.return_date
        and solicitud.return_date < solicitud.travel_date
    ):
        raise ValueError(
            "La fecha de retorno no puede ser anterior a la fecha de viaje."
        )

    detalles_json = [
        dia.model_dump()
        for dia in datos.itinerary_details
    ]

    if not detalles_json:
        raise ValueError("El itinerario debe contener al menos un día.")

    dias_numerados = [
        dia["day"]
        for dia in detalles_json
    ]

    dias_esperados = list(range(1, len(detalles_json) + 1))

    if dias_numerados != dias_esperados:
        raise ValueError(
            "Los días deben estar numerados consecutivamente desde el día 1."
        )

    if solicitud.travel_date and solicitud.return_date:
        duracion = (
            solicitud.return_date - solicitud.travel_date
        ).days

        if len(detalles_json) != duracion:
            raise ValueError(
                f"La solicitud tiene una duración de {duracion} días. "
                f"El itinerario debe contener exactamente {duracion} días."
            )

    itinerario = Itinerary(
        travel_request_id=solicitud.id,
        quote_id=datos.quote_id,
        title=datos.title,
        description=datos.description,
        start_date=solicitud.travel_date,
        end_date=solicitud.return_date,
        total_days=len(detalles_json),
        itinerary_details=json.dumps(
            detalles_json,
            ensure_ascii=False
        ),
        status="generated"
    )

    try:
        db.add(itinerario)
        db.commit()
        db.refresh(itinerario)
        return itinerario

    except Exception:
        db.rollback()
        raise


def obtener_itinerario(db: Session, itinerary_id: int):
    itinerario = (
        db.query(Itinerary)
        .filter(Itinerary.id == itinerary_id)
        .first()
    )

    if not itinerario:
        return None

    return itinerario


def listar_itinerarios(db: Session):
    return (
        db.query(Itinerary)
        .order_by(Itinerary.id.desc())
        .all()
    )
