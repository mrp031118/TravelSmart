
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import IoTDevice, SensorReading
from app.schemas.iot import (
    IoTDeviceResponse,
    SensorReadingCreate,
    SensorReadingResponse
)

router = APIRouter(
    prefix="/iot",
    tags=["IoT"]
)


@router.get("/devices", response_model=list[IoTDeviceResponse])
def listar_dispositivos(db: Session = Depends(get_db)):
    dispositivos = (
        db.query(IoTDevice)
        .order_by(IoTDevice.id.asc())
        .all()
    )

    return dispositivos


@router.get("/readings", response_model=list[SensorReadingResponse])
def listar_lecturas(
    device_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    consulta = db.query(SensorReading)

    if device_id is not None:
        consulta = consulta.filter(
            SensorReading.device_id == device_id
        )

    lecturas = (
        consulta
        .order_by(SensorReading.recorded_at.desc())
        .limit(limit)
        .all()
    )

    return lecturas


@router.post(
    "/readings",
    response_model=SensorReadingResponse,
    status_code=201
)
def registrar_lectura(
    datos: SensorReadingCreate,
    db: Session = Depends(get_db)
):
    dispositivo = (
        db.query(IoTDevice)
        .filter(IoTDevice.id == datos.device_id)
        .first()
    )

    if not dispositivo:
        raise HTTPException(
            status_code=404,
            detail="Dispositivo IoT no encontrado."
        )

    if not dispositivo.is_active:
        raise HTTPException(
            status_code=400,
            detail="El dispositivo IoT está inactivo."
        )

    lectura = SensorReading(
        device_id=datos.device_id,
        reading_type=datos.reading_type,
        reading_value=datos.reading_value,
        unit=datos.unit
    )

    try:
        db.add(lectura)
        db.commit()
        db.refresh(lectura)

        return lectura

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al registrar la lectura del sensor."
        )
