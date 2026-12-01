
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.activity import Activity
from app.schemas.activity import ActivityResponse


router = APIRouter(
    prefix="/activities",
    tags=["Actividades turísticas"]
)


@router.get("/", response_model=list[ActivityResponse])
def listar_actividades(db: Session = Depends(get_db)):
    try:
        actividades = (
            db.query(Activity)
            .options(joinedload(Activity.destination))
            .filter(Activity.is_active == True)
            .order_by(Activity.name.asc())
            .all()
        )

        return [
            {
                "id": actividad.id,
                "destination_id": actividad.destination_id,
                "destination_name": actividad.destination.name,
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

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar las actividades turísticas."
        )
