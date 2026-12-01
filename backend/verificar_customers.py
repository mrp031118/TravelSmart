
from app.database import SessionLocal
from app.models import Customer

db = SessionLocal()

try:
    customers = db.query(Customer).order_by(Customer.id).all()

    for customer in customers:
        print(
            f"ID: {customer.id} | "
            f"Nombre: {customer.first_name} {customer.last_name} | "
            f"Correo: {customer.email}"
        )

    print("\nTotal de clientes:", len(customers))

finally:
    db.close()
