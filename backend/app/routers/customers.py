
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerResponse


router = APIRouter(
    prefix="/customers",
    tags=["Clientes"]
)


@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_cliente(
    datos: CustomerCreate,
    db: Session = Depends(get_db)
):
    # Verificar si el correo ya está registrado
    if datos.email:
        cliente_existente = db.query(Customer).filter(
            Customer.email == datos.email
        ).first()

        if cliente_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un cliente registrado con ese correo."
            )

    nuevo_cliente = Customer(**datos.model_dump())

    try:
        db.add(nuevo_cliente)
        db.commit()
        db.refresh(nuevo_cliente)

        return nuevo_cliente

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo registrar el cliente."
        )
