
from app.schemas.destination import DestinationDetailResponse

print("Esquema cargado correctamente.")

print("\nCampos de DestinationDetailResponse:")

for campo in DestinationDetailResponse.model_fields:
    print("-", campo)

print("\nVerificación completada.")
