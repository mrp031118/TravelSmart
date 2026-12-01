
from app.database import SessionLocal
from app.models import Itinerary, TravelRequest, Destination


def verificar_itineraries():
    db = SessionLocal()

    try:
        itineraries = (
            db.query(Itinerary)
            .order_by(Itinerary.id)
            .all()
        )

        print("\n===== ITINERARIOS REGISTRADOS =====\n")

        for itinerary in itineraries:
            request = db.query(TravelRequest).filter(
                TravelRequest.id == itinerary.travel_request_id
            ).first()

            destination = None

            if request and request.destination_id:
                destination = db.query(Destination).filter(
                    Destination.id == request.destination_id
                ).first()

            print(f"ID: {itinerary.id}")
            print(f"Título: {itinerary.title}")
            print(
                f"Destino: {destination.name}"
                if destination else "Destino: No encontrado"
            )
            print(f"Solicitud relacionada: {itinerary.travel_request_id}")
            print(f"Fecha de inicio: {itinerary.start_date}")
            print(f"Fecha de fin: {itinerary.end_date}")
            print(f"Total de días: {itinerary.total_days}")
            print(f"Estado: {itinerary.status}")
            print("\nDetalle:")
            print(itinerary.itinerary_details)
            print("-" * 60)

        print(f"\nTotal de itinerarios: {len(itineraries)}")

    finally:
        db.close()


if __name__ == "__main__":
    verificar_itineraries()
