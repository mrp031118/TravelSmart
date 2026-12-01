
from app.schemas.destination import DestinationResponse

print("Esquema DestinationResponse cargado correctamente.")
print("Campos del esquema:")

for campo in DestinationResponse.model_fields:
    print("-", campo)
