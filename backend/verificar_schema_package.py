
from app.schemas.package import PackageResponse

print("Esquema PackageResponse cargado correctamente.")
print("Campos del esquema:")

for campo in PackageResponse.model_fields:
    print("-", campo)
