
from app.schemas.quote import (
    QuoteCreate,
    QuoteActivityRequest,
    QuoteResponse,
    QuoteDetailResponse,
    QuoteStatusUpdate
)

print("Verificando esquemas del módulo Quotes...")

# 1. Crear una solicitud de cotización
datos = QuoteCreate(
    travel_request_id=11,
    package_id=1,
    additional_activities=[
        QuoteActivityRequest(activity_id=2)
    ]
)

print("\nSolicitud de cotización:")
print(datos.model_dump())

# 2. Verificar que el estado sea válido
estado = QuoteStatusUpdate(status="sent")

print("\nEstado válido:")
print(estado.model_dump())

# 3. Verificar que los esquemas existan
print("\nEsquemas disponibles:")
print(QuoteCreate)
print(QuoteResponse)
print(QuoteDetailResponse)

print("\nVerificación completada.")
