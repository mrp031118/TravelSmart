
from app.database import SessionLocal
from app.models import Customer, Destination, TravelRequest

db = SessionLocal()

try:
    rows = (
        db.query(TravelRequest, Customer, Destination)
        .join(Customer, TravelRequest.customer_id == Customer.id)
        .join(Destination, TravelRequest.destination_id == Destination.id)
        .order_by(TravelRequest.id)
        .all()
    )

    for request, customer, destination in rows:
        print(
            f"ID: {request.id} | "
            f"Cliente: {customer.first_name} {customer.last_name} | "
            f"Destino: {destination.name} | "
            f"Viajeros: {request.travelers} | "
            f"Presupuesto: S/ {request.budget}"
        )

    print("\nTotal de solicitudes:", len(rows))

finally:
    db.close()
