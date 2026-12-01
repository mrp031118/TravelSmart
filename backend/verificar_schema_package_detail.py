
from app.schemas.package import (
    PackageActivityResponse,
    PackageDetailResponse
)

print("Esquemas cargados correctamente.")

print("\nCampos de PackageActivityResponse:")
for campo in PackageActivityResponse.model_fields:
    print("-", campo)

print("\nCampos de PackageDetailResponse:")
for campo in PackageDetailResponse.model_fields:
    print("-", campo)

print("\nVerificación completada.")
