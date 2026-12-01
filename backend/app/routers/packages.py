
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.package import Package
from app.schemas.package import PackageResponse
from app.models.package_activity import PackageActivity
from app.schemas.package import PackageDetailResponse


router = APIRouter(
    prefix="/packages",
    tags=["Paquetes turísticos"]
)


@router.get("/", response_model=list[PackageResponse])
def listar_paquetes(db: Session = Depends(get_db)):
    try:
        paquetes = (
            db.query(Package)
            .options(joinedload(Package.destination))
            .filter(Package.is_active == True)
            .order_by(Package.name.asc())
            .all()
        )

        return [
            {
                "id": paquete.id,
                "destination_id": paquete.destination_id,
                "destination_name": paquete.destination.name,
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
        ]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar los paquetes turísticos."
        )


@router.get("/{package_id}", response_model=PackageDetailResponse)
def obtener_detalle_paquete(
    package_id: int,
    db: Session = Depends(get_db)
):
    try:
        paquete = (
            db.query(Package)
            .options(
                joinedload(Package.destination),
                joinedload(Package.package_activities)
                .joinedload(PackageActivity.activity)
            )
            .filter(
                Package.id == package_id,
                Package.is_active == True
            )
            .first()
        )

        if paquete is None:
            raise HTTPException(
                status_code=404,
                detail="Paquete turístico no encontrado."
            )

        return {
            "id": paquete.id,
            "destination_id": paquete.destination_id,
            "destination_name": paquete.destination.name,
            "name": paquete.name,
            "description": paquete.description,
            "duration_days": paquete.duration_days,
            "base_price_per_person": paquete.base_price_per_person,
            "currency": paquete.currency,
            "includes": paquete.includes,
            "excludes": paquete.excludes,
            "max_group_size": paquete.max_group_size,
            "is_active": paquete.is_active,
            "created_at": paquete.created_at,
            "activities": [
                {
                    "activity_id": relacion.activity.id,
                    "name": relacion.activity.name,
                    "description": relacion.activity.description,
                    "duration_hours": relacion.activity.duration_hours,
                    "price_per_person": relacion.activity.price_per_person,
                    "currency": relacion.activity.currency,
                    "is_included": relacion.is_included,
                    "display_order": relacion.display_order
                }
                for relacion in sorted(
                    paquete.package_activities,
                    key=lambda item: item.display_order
                )
                if relacion.activity.is_active
            ]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al consultar el detalle del paquete turístico."
        )
