
from app.database import SessionLocal
from app.schemas.itinerary import ItineraryCreate, ItineraryDay
from app.services.itinerary_service import crear_itinerario


db = SessionLocal()

try:
    # Buscar una solicitud existente
    solicitud_id = 11

    # PRUEBA 1: Días mal numerados
    datos_numeracion = ItineraryCreate(
        travel_request_id=solicitud_id,
        title="Prueba de numeración",
        description="Prueba de validación",
        itinerary_details=[
            ItineraryDay(
                day=1,
                title="Día 1",
                activities=["Actividad 1"]
            ),
            ItineraryDay(
                day=3,
                title="Día 3",
                activities=["Actividad 2"]
            ),
            ItineraryDay(
                day=4,
                title="Día 4",
                activities=["Actividad 3"]
            ),
            ItineraryDay(
                day=5,
                title="Día 5",
                activities=["Actividad 4"]
            ),
            ItineraryDay(
                day=6,
                title="Día 6",
                activities=["Actividad 5"]
            )
        ]
    )

    try:
        crear_itinerario(db, datos_numeracion)
        print("ERROR: Se aceptaron días mal numerados.")

    except ValueError as error:
        print("PRUEBA 1 CORRECTA:", error)

    # PRUEBA 2: Duración incorrecta
    datos_duracion = ItineraryCreate(
        travel_request_id=solicitud_id,
        title="Prueba de duración",
        description="Prueba de validación",
        itinerary_details=[
            ItineraryDay(
                day=1,
                title="Día 1",
                activities=["Actividad 1"]
            ),
            ItineraryDay(
                day=2,
                title="Día 2",
                activities=["Actividad 2"]
            )
        ]
    )

    try:
        crear_itinerario(db, datos_duracion)
        print("ERROR: Se aceptó una duración incorrecta.")

    except ValueError as error:
        print("PRUEBA 2 CORRECTA:", error)

finally:
    db.close()
