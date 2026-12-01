
from app.database import SessionLocal
from app.models import Customer

CUSTOMERS = [
    {
        "first_name": "Carlos",
        "last_name": "Ramirez Torres",
        "email": "carlos.ramirez@example.com",
        "phone": "900111222",
        "document_type": "DNI",
        "document_number": "70000001"
    },
    {
        "first_name": "Lucia",
        "last_name": "Fernandez Ruiz",
        "email": "lucia.fernandez@example.com",
        "phone": "900222333",
        "document_type": "DNI",
        "document_number": "70000002"
    },
    {
        "first_name": "Andres",
        "last_name": "Castillo Mendoza",
        "email": "andres.castillo@example.com",
        "phone": "900333444",
        "document_type": "DNI",
        "document_number": "70000003"
    },
    {
        "first_name": "Valeria",
        "last_name": "Gonzales Perez",
        "email": "valeria.gonzales@example.com",
        "phone": "900444555",
        "document_type": "DNI",
        "document_number": "70000004"
    },
    {
        "first_name": "Diego",
        "last_name": "Morales Vargas",
        "email": "diego.morales@example.com",
        "phone": "900555666",
        "document_type": "DNI",
        "document_number": "70000005"
    }
]


def seed_customers():
    db = SessionLocal()

    try:
        for data in CUSTOMERS:
            existing = db.query(Customer).filter(
                Customer.email == data["email"]
            ).first()

            if existing:
                print(f"Ya existe: {data['first_name']} {data['last_name']}")
                continue

            customer = Customer(**data)
            db.add(customer)

            print(f"Agregado: {data['first_name']} {data['last_name']}")

        db.commit()
        print("\nCarga de clientes finalizada correctamente.")

    except Exception as e:
        db.rollback()
        print(f"Error al registrar clientes: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    seed_customers()
