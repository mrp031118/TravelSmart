from app.schemas.travel_request import (
    TravelRequestCreate,
    TravelRequestResponse
)

print("Esquemas cargados correctamente.")

print("\nCampos de TravelRequestCreate:")
for campo in TravelRequestCreate.model_fields:
    print("-", campo)

print("\nCampos de TravelRequestResponse:")
for campo in TravelRequestResponse.model_fields:
    print("-", campo)

print("\nVerificación completada.")