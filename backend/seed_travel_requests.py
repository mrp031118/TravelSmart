
from datetime import date

from app.database import SessionLocal
from app.models import Customer, Destination, TravelRequest


TRAVEL_REQUESTS = [
    {
        "customer_email": "carlos.ramirez@example.com",
        "destination": "Cusco",
        "travel_date": date(2027, 1, 15),
        "return_date": date(2027, 1, 20),
        "travelers": 2,
        "budget": 4500.00,
        "preferences": "Turismo cultural, visita a Machu Picchu y Valle Sagrado.",
        "status": "pending"
    },
    {
        "customer_email": "lucia.fernandez@example.com",
        "destination": "Arequipa",
        "travel_date": date(2027, 2, 10),
        "return_date": date(2027, 2, 13),
        "travelers": 2,
        "budget": 2500.00,
        "preferences": "Gastronomía local, arquitectura colonial y paisajes.",
        "status": "pending"
    },
    {
        "customer_email": "andres.castillo@example.com",
        "destination": "Paracas",
        "travel_date": date(2027, 1, 25),
        "return_date": date(2027, 1, 27),
        "travelers": 3,
        "budget": 3000.00,
        "preferences": "Paseos en bote, naturaleza y actividades familiares.",
        "status": "pending"
    },
    {
        "customer_email": "valeria.gonzales@example.com",
        "destination": "Ica",
        "travel_date": date(2027, 3, 5),
        "return_date": date(2027, 3, 7),
        "travelers": 2,
        "budget": 2000.00,
        "preferences": "Visitar Huacachina y conocer bodegas vitivinícolas.",
        "status": "pending"
    },
    {
        "customer_email": "diego.morales@example.com",
        "destination": "Tarapoto",
        "travel_date": date(2027, 2, 18),
        "return_date": date(2027, 2, 23),
        "travelers": 4,
        "budget": 5500.00,
        "preferences": "Ecoturismo, cataratas, lagunas y aventura.",
        "status": "pending"
    },
    {
        "customer_email": "carlos.ramirez@example.com",
        "destination": "Arequipa",
        "travel_date": date(2027, 4, 10),
        "return_date": date(2027, 4, 14),
        "travelers": 2,
        "budget": 3200.00,
        "preferences": "Excursión al Cañón del Colca y turismo gastronómico.",
        "status": "pending"
    },
    {
        "customer_email": "lucia.fernandez@example.com",
        "destination": "Cusco",
        "travel_date": date(2027, 5, 2),
        "return_date": date(2027, 5, 6),
        "travelers": 3,
        "budget": 5000.00,
        "preferences": "Turismo histórico, fotografía y visitas guiadas.",
        "status": "pending"
    },
    {
        "customer_email": "andres.castillo@example.com",
        "destination": "Ica",
        "travel_date": date(2027, 3, 20),
        "return_date": date(2027, 3, 22),
        "travelers": 2,
        "budget": 1800.00,
        "preferences": "Huacachina, actividades recreativas y gastronomía.",
        "status": "pending"
    },
    {
        "customer_email": "valeria.gonzales@example.com",
        "destination": "Paracas",
        "travel_date": date(2027, 6, 12),
        "return_date": date(2027, 6, 14),
        "travelers": 4,
        "budget": 3800.00,
        "preferences": "Islas Ballestas y Reserva Nacional de Paracas.",
        "status": "pending"
    },
    {
        "customer_email": "diego.morales@example.com",
        "destination": "Tarapoto",
        "travel_date": date(2027, 7, 8),
        "return_date": date(2027, 7, 13),
        "travelers": 2,
        "budget": 3500.00,
        "preferences": "Naturaleza amazónica, Laguna Azul y cataratas.",
        "status": "pending"
    }
]


def seed_travel_requests():
    db = SessionLocal()

    try:
        inserted = 0

        for data in TRAVEL_REQUESTS:
            customer = db.query(Customer).filter(
                Customer.email == data["customer_email"]
            ).first()

            destination = db.query(Destination).filter(
                Destination.name == data["destination"]
            ).first()

            if not customer or not destination:
                print(f"No se encontró cliente o destino: {data}")
                continue

            existing = db.query(TravelRequest).filter(
                TravelRequest.customer_id == customer.id,
                TravelRequest.destination_id == destination.id,
                TravelRequest.travel_date == data["travel_date"]
            ).first()

            if existing:
                print(
                    f"Ya existe solicitud para "
                    f"{customer.first_name} - {destination.name}"
                )
                continue

            request = TravelRequest(
                customer_id=customer.id,
                destination_id=destination.id,
                travel_date=data["travel_date"],
                return_date=data["return_date"],
                travelers=data["travelers"],
                budget=data["budget"],
                currency="PEN",
                preferences=data["preferences"],
                status=data["status"]
            )

            db.add(request)
            inserted += 1

            print(
                f"Agregada: {customer.first_name} -> "
                f"{destination.name}"
            )

        db.commit()

        print(f"\nSolicitudes nuevas registradas: {inserted}")
        print("Carga de solicitudes finalizada.")

    except Exception as e:
        db.rollback()
        print(f"Error al registrar solicitudes: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    seed_travel_requests()
