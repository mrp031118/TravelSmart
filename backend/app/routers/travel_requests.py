from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.travel_request import TravelRequest
from app.models.customer import Customer
from app.models.destination import Destination

from app.schemas.travel_request import (
    TravelRequestCreate,
    TravelRequestResponse,
    TravelRequestDetailResponse,
    TravelRequestStatusUpdate
)

router = APIRouter(
    prefix="/travel-requests",
    tags=["Solicitudes de viaje"]
)


@router.post(
    "/",
    response_model=TravelRequestResponse,
    status_code=201
)
def crear_solicitud(
    solicitud: TravelRequestCreate,
    db: Session = Depends(get_db)
):
    try:
        # Verificar que el cliente exista
        cliente = (
            db.query(Customer)
            .filter(Customer.id == solicitud.customer_id)
            .first()
        )

        if cliente is None:
            raise HTTPException(
                status_code=404,
                detail="Cliente no encontrado."
            )

        # Verificar que el destino exista, si fue indicado
        if solicitud.destination_id is not None:
            destino = (
                db.query(Destination)
                .filter(
                    Destination.id == solicitud.destination_id,
                    Destination.is_active == True
                )
                .first()
            )

            if destino is None:
                raise HTTPException(
                    status_code=404,
                    detail="Destino turístico no encontrado o inactivo."
                )

        # Crear la solicitud
        nueva_solicitud = TravelRequest(
            customer_id=solicitud.customer_id,
            destination_id=solicitud.destination_id,
            travel_date=solicitud.travel_date,
            return_date=solicitud.return_date,
            travelers=solicitud.travelers,
            budget=solicitud.budget,
            currency=solicitud.currency,
            preferences=solicitud.preferences,
            status="pending"
        )

        db.add(nueva_solicitud)
        db.commit()
        db.refresh(nueva_solicitud)

        return nueva_solicitud

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al registrar la solicitud de viaje."
        )



@router.get(
    "/",
    response_model=list[TravelRequestDetailResponse]
)
def listar_solicitudes(db: Session = Depends(get_db)):
    try:
        solicitudes = (
            db.query(TravelRequest)
            .options(
                joinedload(TravelRequest.customer),
                joinedload(TravelRequest.destination)
            )
            .order_by(TravelRequest.id.desc())
            .all()
        )

        return [
            {
                "id": solicitud.id,
                "customer_id": solicitud.customer_id,
                "customer_name": (
                    f"{solicitud.customer.first_name} "
                    f"{solicitud.customer.last_name}"
                ),
                "destination_id": solicitud.destination_id,
                "destination_name": (
                    solicitud.destination.name
                    if solicitud.destination is not None
                    else None
                ),
                "travel_date": solicitud.travel_date,
                "return_date": solicitud.return_date,
                "travelers": solicitud.travelers,
                "budget": solicitud.budget,
                "currency": solicitud.currency,
                "preferences": solicitud.preferences,
                "status": solicitud.status,
                "created_at": solicitud.created_at,
                "updated_at": solicitud.updated_at
            }
            for solicitud in solicitudes
        ]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar las solicitudes de viaje."
        )


@router.get(
    "/{request_id}",
    response_model=TravelRequestDetailResponse
)
def obtener_solicitud(
    request_id: int,
    db: Session = Depends(get_db)
):
    try:
        solicitud = (
            db.query(TravelRequest)
            .options(
                joinedload(TravelRequest.customer),
                joinedload(TravelRequest.destination)
            )
            .filter(TravelRequest.id == request_id)
            .first()
        )

        if solicitud is None:
            raise HTTPException(
                status_code=404,
                detail="Solicitud de viaje no encontrada."
            )

        return {
            "id": solicitud.id,
            "customer_id": solicitud.customer_id,
            "customer_name": (
                f"{solicitud.customer.first_name} "
                f"{solicitud.customer.last_name}"
            ),
            "destination_id": solicitud.destination_id,
            "destination_name": (
                solicitud.destination.name
                if solicitud.destination is not None
                else None
            ),
            "travel_date": solicitud.travel_date,
            "return_date": solicitud.return_date,
            "travelers": solicitud.travelers,
            "budget": solicitud.budget,
            "currency": solicitud.currency,
            "preferences": solicitud.preferences,
            "status": solicitud.status,
            "created_at": solicitud.created_at,
            "updated_at": solicitud.updated_at
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar la solicitud de viaje."
        )


@router.patch(
    "/{request_id}/status",
    response_model=TravelRequestDetailResponse
)
def actualizar_estado_solicitud(
    request_id: int,
    datos: TravelRequestStatusUpdate,
    db: Session = Depends(get_db)
):
    try:
        solicitud = (
            db.query(TravelRequest)
            .options(
                joinedload(TravelRequest.customer),
                joinedload(TravelRequest.destination)
            )
            .filter(TravelRequest.id == request_id)
            .first()
        )

        if solicitud is None:
            raise HTTPException(
                status_code=404,
                detail="Solicitud de viaje no encontrada."
            )

        # Actualizar únicamente el estado
        solicitud.status = datos.status

        db.commit()
        db.refresh(solicitud)

        return {
            "id": solicitud.id,
            "customer_id": solicitud.customer_id,
            "customer_name": (
                f"{solicitud.customer.first_name} "
                f"{solicitud.customer.last_name}"
            ),
            "destination_id": solicitud.destination_id,
            "destination_name": (
                solicitud.destination.name
                if solicitud.destination is not None
                else None
            ),
            "travel_date": solicitud.travel_date,
            "return_date": solicitud.return_date,
            "travelers": solicitud.travelers,
            "budget": solicitud.budget,
            "currency": solicitud.currency,
            "preferences": solicitud.preferences,
            "status": solicitud.status,
            "created_at": solicitud.created_at,
            "updated_at": solicitud.updated_at
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el estado de la solicitud."
        )
