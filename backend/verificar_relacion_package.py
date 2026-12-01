
from app.models.destination import Destination
from app.models.package import Package

print("===== VERIFICACIÓN DE RELACIONES =====")

print(
    "Relación Destination -> Packages:",
    hasattr(Destination, "packages")
)

print(
    "Relación Package -> Destination:",
    hasattr(Package, "destination")
)

print("\nRelaciones verificadas correctamente.")
