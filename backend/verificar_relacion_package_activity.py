
from sqlalchemy.orm import configure_mappers

from app.models.package import Package
from app.models.package_activity import PackageActivity
from app.models.activity import Activity

# Comprobar que SQLAlchemy pueda configurar las relaciones
configure_mappers()

print("Modelos cargados correctamente.")

print(
    "Package -> PackageActivity:",
    hasattr(Package, "package_activities")
)

print(
    "PackageActivity -> Package:",
    hasattr(PackageActivity, "package")
)

print(
    "PackageActivity -> Activity:",
    hasattr(PackageActivity, "activity")
)

print(
    "Activity -> PackageActivity:",
    hasattr(Activity, "package_activities")
)

print("\nVerificación completada.")
