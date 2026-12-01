
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.customer import Customer


db: Session = SessionLocal()

try:
    clientes = (
        db.query(Customer)
        .order_by(Customer.id.asc())
        .all()
    )

    print("CLIENTES REGISTRADOS EN TRAVELSMART AI")
    print("-" * 55)

    for cliente in clientes:
        print(f"ID: {cliente.id}")
        print(f"Nombre: {cliente.first_name} {cliente.last_name}")
        print(f"Correo: {cliente.email}")
        print(f"Teléfono: {cliente.phone}")
        print("-" * 55)

    print(f"Total de clientes: {len(clientes)}")

finally:
    db.close()
