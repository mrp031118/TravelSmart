
from app.models.destination import Destination
from app.models.activity import Activity

print("Modelos cargados correctamente.")

print(
    "Relación Destination -> Activity:",
    hasattr(Destination, "activities")
)

print(
    "Relación Activity -> Destination:",
    hasattr(Activity, "destination")
)

print("\nVerificación completada.")
