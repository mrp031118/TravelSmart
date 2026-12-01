
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Destination, Activity


ACTIVITIES = [
    {
        "destination": "Cusco",
        "name": "Visita guiada a Machu Picchu",
        "description": "Recorrido guiado por el santuario histórico de Machu Picchu.",
        "duration_hours": 5,
        "price_per_person": 250.00
    },
    {
        "destination": "Cusco",
        "name": "Tour Valle Sagrado",
        "description": "Visita a Pisac, Ollantaytambo y otros atractivos del Valle Sagrado.",
        "duration_hours": 8,
        "price_per_person": 180.00
    },
    {
        "destination": "Cusco",
        "name": "City Tour Cusco",
        "description": "Recorrido por la Plaza de Armas, Qorikancha y sitios arqueológicos.",
        "duration_hours": 4,
        "price_per_person": 90.00
    },
    {
        "destination": "Arequipa",
        "name": "Visita al Monasterio de Santa Catalina",
        "description": "Recorrido cultural por el histórico monasterio de Santa Catalina.",
        "duration_hours": 2,
        "price_per_person": 45.00
    },
    {
        "destination": "Arequipa",
        "name": "Excursión al Cañón del Colca",
        "description": "Excursión turística por los paisajes y miradores del valle del Colca.",
        "duration_hours": 10,
        "price_per_person": 160.00
    },
    {
        "destination": "Arequipa",
        "name": "Tour gastronómico arequipeño",
        "description": "Experiencia para conocer platos tradicionales de Arequipa.",
        "duration_hours": 3,
        "price_per_person": 80.00
    },
    {
        "destination": "Paracas",
        "name": "Tour Islas Ballestas",
        "description": "Paseo turístico en embarcación por las Islas Ballestas.",
        "duration_hours": 2,
        "price_per_person": 75.00
    },
    {
        "destination": "Paracas",
        "name": "Recorrido Reserva Nacional de Paracas",
        "description": "Visita a los principales paisajes y playas de la reserva.",
        "duration_hours": 4,
        "price_per_person": 100.00
    },
    {
        "destination": "Paracas",
        "name": "Experiencia gastronómica marina",
        "description": "Experiencia culinaria con platos tradicionales de la costa.",
        "duration_hours": 2,
        "price_per_person": 65.00
    },
    {
        "destination": "Ica",
        "name": "Visita al oasis de Huacachina",
        "description": "Recorrido turístico por el oasis y sus alrededores.",
        "duration_hours": 2,
        "price_per_person": 50.00
    },
    {
        "destination": "Ica",
        "name": "Tour de bodegas vitivinícolas",
        "description": "Visita demostrativa a bodegas tradicionales de Ica.",
        "duration_hours": 3,
        "price_per_person": 85.00
    },
    {
        "destination": "Ica",
        "name": "Ruta cultural de Ica",
        "description": "Recorrido por atractivos culturales y turísticos de la ciudad.",
        "duration_hours": 3,
        "price_per_person": 60.00
    },
    {
        "destination": "Tarapoto",
        "name": "Visita a las cataratas de Ahuashiyacu",
        "description": "Excursión guiada hacia las cataratas de Ahuashiyacu.",
        "duration_hours": 4,
        "price_per_person": 90.00
    },
    {
        "destination": "Tarapoto",
        "name": "Visita a Laguna Azul",
        "description": "Experiencia turística en la laguna y sus paisajes naturales.",
        "duration_hours": 8,
        "price_per_person": 130.00
    },
    {
        "destination": "Tarapoto",
        "name": "Tour de naturaleza amazónica",
        "description": "Recorrido interpretativo por paisajes y espacios naturales de la región.",
        "duration_hours": 5,
        "price_per_person": 110.00
    }
]


def seed_activities(db: Session):
    for activity_data in ACTIVITIES:

        destination = (
            db.query(Destination)
            .filter(Destination.name == activity_data["destination"])
            .first()
        )

        if not destination:
            raise ValueError(
                f"No existe el destino: {activity_data['destination']}"
            )

        existing_activity = (
            db.query(Activity)
            .filter(
                Activity.destination_id == destination.id,
                Activity.name == activity_data["name"]
            )
            .first()
        )

        if existing_activity:
            print(f"Ya existe: {activity_data['name']}")
            continue

        data = activity_data.copy()
        data.pop("destination")

        activity = Activity(
            destination_id=destination.id,
            currency="PEN",
            **data
        )

        db.add(activity)
        print(f"Agregada: {activity_data['name']}")

    db.commit()


def main():
    db = SessionLocal()

    try:
        seed_activities(db)
        print("\nCarga de actividades finalizada correctamente.")

    except Exception as error:
        db.rollback()
        print(f"Error durante la carga: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
