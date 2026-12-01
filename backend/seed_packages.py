
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Destination, Package


PACKAGES = [
    {
        "destination": "Cusco",
        "name": "Cusco Clásico",
        "description": "Recorrido por los principales atractivos históricos de Cusco y Machu Picchu.",
        "duration_days": 5,
        "base_price_per_person": 1850.00,
        "currency": "PEN",
        "includes": "Alojamiento, desayunos, transporte turístico y visitas guiadas.",
        "excludes": "Vuelos, almuerzos y gastos personales.",
        "max_group_size": 15
    },
    {
        "destination": "Cusco",
        "name": "Aventura Valle Sagrado",
        "description": "Experiencia turística por Pisac, Ollantaytambo y paisajes del Valle Sagrado.",
        "duration_days": 4,
        "base_price_per_person": 1450.00,
        "currency": "PEN",
        "includes": "Alojamiento, transporte y guía turístico.",
        "excludes": "Alimentación no especificada y gastos personales.",
        "max_group_size": 12
    },
    {
        "destination": "Arequipa",
        "name": "Arequipa Cultural",
        "description": "Conoce el centro histórico, monasterio de Santa Catalina y gastronomía local.",
        "duration_days": 3,
        "base_price_per_person": 950.00,
        "currency": "PEN",
        "includes": "Alojamiento, desayuno y recorridos guiados.",
        "excludes": "Almuerzos, cenas y gastos personales.",
        "max_group_size": 15
    },
    {
        "destination": "Arequipa",
        "name": "Aventura Cañón del Colca",
        "description": "Viaje por los paisajes del valle del Colca y sus principales miradores.",
        "duration_days": 4,
        "base_price_per_person": 1350.00,
        "currency": "PEN",
        "includes": "Transporte turístico, alojamiento y guía.",
        "excludes": "Alimentación y entradas no especificadas.",
        "max_group_size": 12
    },
    {
        "destination": "Paracas",
        "name": "Paracas Marina",
        "description": "Experiencia turística por las Islas Ballestas y la costa de Paracas.",
        "duration_days": 2,
        "base_price_per_person": 650.00,
        "currency": "PEN",
        "includes": "Alojamiento, transporte local y guía.",
        "excludes": "Alimentación y gastos personales.",
        "max_group_size": 15
    },
    {
        "destination": "Ica",
        "name": "Ica y Huacachina",
        "description": "Conoce el oasis de Huacachina y los atractivos turísticos de Ica.",
        "duration_days": 2,
        "base_price_per_person": 580.00,
        "currency": "PEN",
        "includes": "Alojamiento y recorrido turístico.",
        "excludes": "Alimentación y gastos personales.",
        "max_group_size": 15
    },
    {
        "destination": "Tarapoto",
        "name": "Tarapoto Natural",
        "description": "Explora cataratas, lagunas y paisajes naturales de la región San Martín.",
        "duration_days": 4,
        "base_price_per_person": 1250.00,
        "currency": "PEN",
        "includes": "Alojamiento, transporte turístico y guía.",
        "excludes": "Alimentación y gastos personales.",
        "max_group_size": 12
    },
    {
        "destination": "Tarapoto",
        "name": "Tarapoto Aventura",
        "description": "Experiencia de naturaleza y aventura en los principales atractivos de Tarapoto.",
        "duration_days": 5,
        "base_price_per_person": 1600.00,
        "currency": "PEN",
        "includes": "Alojamiento, transporte y actividades guiadas.",
        "excludes": "Alimentación y gastos personales.",
        "max_group_size": 10
    }
]


def seed_packages(db: Session):
    for package_data in PACKAGES:

        destination = (
            db.query(Destination)
            .filter(Destination.name == package_data["destination"])
            .first()
        )

        if not destination:
            raise ValueError(
                f"No existe el destino: {package_data['destination']}"
            )

        existing_package = (
            db.query(Package)
            .filter(
                Package.destination_id == destination.id,
                Package.name == package_data["name"]
            )
            .first()
        )

        if existing_package:
            print(f"Ya existe: {package_data['name']}")
            continue

        data = package_data.copy()
        data.pop("destination")

        package = Package(
            destination_id=destination.id,
            **data
        )

        db.add(package)
        print(f"Agregado: {package_data['name']}")

    db.commit()


def main():
    db = SessionLocal()

    try:
        seed_packages(db)
        print("\nCarga de paquetes finalizada correctamente.")

    except Exception as error:
        db.rollback()
        print(f"Error durante la carga: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
