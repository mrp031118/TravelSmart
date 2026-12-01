
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.destination import Destination
from app.schemas.destination import DestinationResponse

from sqlalchemy.orm import joinedload

from app.models.package import Package
from app.models.activity import Activity
from app.schemas.destination import DestinationDetailResponse


router = APIRouter(
    prefix="/destinations",
    tags=["Destinos"]
)


@router.get("/", response_model=list[DestinationResponse])
def listar_destinos(db: Session = Depends(get_db)):
    try:
        destinos = (
            db.query(Destination)
            .filter(Destination.is_active == True)
            .order_by(Destination.name.asc())
            .all()
        )

        return destinos

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar los destinos turísticos."
        )


@router.get("/{destination_id}", response_model=DestinationDetailResponse)
def obtener_detalle_destino(
    destination_id: int,
    db: Session = Depends(get_db)
):
    try:
        destino = (
            db.query(Destination)
            .options(
                joinedload(Destination.packages),
                joinedload(Destination.activities)
            )
            .filter(
                Destination.id == destination_id,
                Destination.is_active == True
            )
            .first()
        )

        if destino is None:
            raise HTTPException(
                status_code=404,
                detail="Destino turístico no encontrado."
            )

        paquetes = [
            paquete
            for paquete in destino.packages
            if paquete.is_active
        ]

        actividades = [
            actividad
            for actividad in destino.activities
            if actividad.is_active
        ]

        return {
            "id": destino.id,
            "name": destino.name,
            "region": destino.region,
            "country": destino.country,
            "description": destino.description,
            "climate": destino.climate,
            "best_season": destino.best_season,
            "is_active": destino.is_active,
            "created_at": destino.created_at,
            "packages": [
                {
                    "id": paquete.id,
                    "destination_id": paquete.destination_id,
                    "destination_name": destino.name,
                    "name": paquete.name,
                    "description": paquete.description,
                    "duration_days": paquete.duration_days,
                    "base_price_per_person": paquete.base_price_per_person,
                    "currency": paquete.currency,
                    "includes": paquete.includes,
                    "excludes": paquete.excludes,
                    "max_group_size": paquete.max_group_size,
                    "is_active": paquete.is_active,
                    "created_at": paquete.created_at
                }
                for paquete in paquetes
            ],
            "activities": [
                {
                    "id": actividad.id,
                    "destination_id": actividad.destination_id,
                    "destination_name": destino.name,
                    "name": actividad.name,
                    "description": actividad.description,
                    "duration_hours": actividad.duration_hours,
                    "price_per_person": actividad.price_per_person,
                    "currency": actividad.currency,
                    "is_active": actividad.is_active,
                    "created_at": actividad.created_at
                }
                for actividad in actividades
            ]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar el detalle del destino turístico."
        )
