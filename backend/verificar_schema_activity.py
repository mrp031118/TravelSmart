
from app.schemas.activity import ActivityResponse

print("Esquema ActivityResponse cargado correctamente.")
print("Campos del esquema:")

for campo in ActivityResponse.model_fields:
    print("-", campo)
