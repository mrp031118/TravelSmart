
from app.database import SessionLocal

from app.schemas.quote import QuoteCreate
from app.services.quote_service import (
    obtener_datos_cotizacion,
    calcular_cotizacion
)

db = SessionLocal()

try:
    print("VERIFICACIÓN DE COTIZACIÓN CON POSTGRESQL")
    print("------------------------------------------")

    datos = QuoteCreate(
        travel_request_id=11,
        package_id=1,
        additional_activities=[
            {"activity_id": 2}
        ]
    )

    resultado = obtener_datos_cotizacion(db, datos)

    solicitud = resultado["solicitud"]
    paquete = resultado["paquete"]
    actividades = resultado["actividades_adicionales"]

    print(f"Solicitud: {solicitud.id}")
    print(f"Destino ID: {solicitud.destination_id}")
    print(f"Viajeros: {solicitud.travelers}")

    print(f"\nPaquete: {paquete.name}")
    print(
        f"Precio por persona: "
        f"S/ {paquete.base_price_per_person:.2f}"
    )

    precios_actividades = []

    print("\nActividades adicionales:")

    for actividad in actividades:
        print(
            f"- {actividad.name}: "
            f"S/ {actividad.price_per_person:.2f}"
        )

        precios_actividades.append(
            actividad.price_per_person
        )

    cotizacion = calcular_cotizacion(
        precio_paquete=paquete.base_price_per_person,
        cantidad_viajeros=solicitud.travelers,
        actividades_adicionales=precios_actividades
    )

    print("\nRESULTADO DEL CÁLCULO")
    for concepto, importe in cotizacion.items():
        print(f"{concepto}: S/ {importe:.2f}")

    print("\nVerificación completada.")

except Exception as error:
    print(f"Error durante la verificación: {error}")

finally:
    db.close()
