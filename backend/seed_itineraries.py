
from app.database import SessionLocal
from app.models import Itinerary, TravelRequest, Destination


ITINERARIES = [
    {
        "travel_request_id": 1,
        "title": "Itinerario turístico Cusco Clásico",
        "description": "Plan de viaje para conocer los principales atractivos de Cusco.",
        "itinerary_details": """
Día 1: Llegada a Cusco, traslado y recorrido por el centro histórico.
Día 2: Visita guiada a Machu Picchu.
Día 3: Recorrido por el Valle Sagrado.
Día 4: City Tour Cusco y visita a sitios arqueológicos.
Día 5: Actividades libres y retorno.
"""
    },
    {
        "travel_request_id": 2,
        "title": "Itinerario cultural por Arequipa",
        "description": "Experiencia cultural y gastronómica en la ciudad de Arequipa.",
        "itinerary_details": """
Día 1: Llegada a Arequipa y recorrido por la Plaza de Armas.
Día 2: Visita al Monasterio de Santa Catalina y experiencia gastronómica.
Día 3: Tiempo libre y retorno.
"""
    },
    {
        "travel_request_id": 3,
        "title": "Itinerario marino en Paracas",
        "description": "Experiencia turística para conocer los atractivos marinos y naturales de Paracas.",
        "itinerary_details": """
Día 1: Llegada a Paracas y visita a las Islas Ballestas.
Día 2: Recorrido por la Reserva Nacional de Paracas y retorno.
"""
    },
    {
        "travel_request_id": 4,
        "title": "Itinerario de aventura en Ica",
        "description": "Recorrido por el oasis de Huacachina y atractivos culturales de Ica.",
        "itinerary_details": """
Día 1: Llegada a Ica y visita al oasis de Huacachina.
Día 2: Tour de bodegas vitivinícolas y ruta cultural de Ica.
"""
    },
    {
        "travel_request_id": 5,
        "title": "Itinerario natural por Tarapoto",
        "description": "Plan de viaje para conocer los atractivos naturales de Tarapoto.",
        "itinerary_details": """
Día 1: Llegada a Tarapoto y recorrido por la ciudad.
Día 2: Visita a las cataratas de Ahuashiyacu.
Día 3: Tour de naturaleza amazónica.
Día 4: Visita a Laguna Azul.
Día 5: Tiempo libre y retorno.
"""
    }
]


def seed_itineraries():
    db = SessionLocal()

    try:
        inserted = 0

        for data in ITINERARIES:
            request = db.query(TravelRequest).filter(
                TravelRequest.id == data["travel_request_id"]
            ).first()

            if not request:
                print(
                    f"No existe la solicitud ID: "
                    f"{data['travel_request_id']}"
                )
                continue

            existing = db.query(Itinerary).filter(
                Itinerary.travel_request_id == request.id,
                Itinerary.title == data["title"]
            ).first()

            if existing:
                print(f"Ya existe: {data['title']}")
                continue

            destination = None

            if request.destination_id:
                destination = db.query(Destination).filter(
                    Destination.id == request.destination_id
                ).first()

            total_days = (
                (request.return_date - request.travel_date).days
                if request.travel_date and request.return_date
                else 1
            )

            itinerary = Itinerary(
                travel_request_id=request.id,
                title=data["title"],
                description=data["description"],
                start_date=request.travel_date,
                end_date=request.return_date,
                total_days=total_days,
                itinerary_details=data["itinerary_details"].strip(),
                status="generated"
            )

            db.add(itinerary)
            inserted += 1

            destination_name = (
                destination.name if destination else "Sin destino"
            )

            print(
                f"Agregado: {data['title']} | "
                f"Destino: {destination_name}"
            )

        db.commit()

        print("\nItinerarios nuevos registrados:", inserted)
        print("Carga de itinerarios finalizada.")

    except Exception as e:
        db.rollback()
        print("Error al registrar itinerarios:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_itineraries()
