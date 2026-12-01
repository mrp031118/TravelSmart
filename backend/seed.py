
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Destination


DESTINATIONS = [
    {
        "name": "Cusco",
        "region": "Cusco",
        "country": "Perú",
        "description": "Destino histórico y cultural conocido por Machu Picchu, el Valle Sagrado y su patrimonio inca.",
        "climate": "Templado y frío en zonas altas",
        "best_season": "Mayo a septiembre"
    },
    {
        "name": "Arequipa",
        "region": "Arequipa",
        "country": "Perú",
        "description": "Ciudad conocida por su arquitectura de sillar, gastronomía y paisajes volcánicos.",
        "climate": "Seco y templado",
        "best_season": "Abril a noviembre"
    },
    {
        "name": "Paracas",
        "region": "Ica",
        "country": "Perú",
        "description": "Destino costero conocido por la Reserva Nacional de Paracas y las Islas Ballestas.",
        "climate": "Desértico y templado",
        "best_season": "Diciembre a abril"
    },
    {
        "name": "Ica",
        "region": "Ica",
        "country": "Perú",
        "description": "Destino turístico conocido por el oasis de Huacachina, sus dunas y su tradición vitivinícola.",
        "climate": "Desértico y cálido",
        "best_season": "Todo el año"
    },
    {
        "name": "Tarapoto",
        "region": "San Martín",
        "country": "Perú",
        "description": "Destino amazónico conocido por sus cataratas, lagunas y paisajes naturales.",
        "climate": "Tropical cálido y húmedo",
        "best_season": "Mayo a octubre"
    }
]


def seed_destinations(db: Session):
    for destination_data in DESTINATIONS:

        existing_destination = (
            db.query(Destination)
            .filter(Destination.name == destination_data["name"])
            .first()
        )

        if existing_destination:
            print(f"Ya existe: {destination_data['name']}")
            continue

        destination = Destination(**destination_data)
        db.add(destination)
        print(f"Agregado: {destination_data['name']}")

    db.commit()


def main():
    db = SessionLocal()

    try:
        seed_destinations(db)
        print("\nCarga de destinos finalizada correctamente.")

    except Exception as error:
        db.rollback()
        print(f"Error durante la carga: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
