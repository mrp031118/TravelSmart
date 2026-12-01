from app.models.travel_request import TravelRequest

print("VERIFICACIÓN DE RELACIONES")
print("-" * 40)

print(
    "Relación con Customer:",
    hasattr(TravelRequest, "customer")
)

print(
    "Relación con Destination:",
    hasattr(TravelRequest, "destination")
)

print("\nVerificación completada.")