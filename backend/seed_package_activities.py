
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Package, Activity, PackageActivity


PACKAGE_ACTIVITIES = {
    "Cusco Clásico": [
        ("Visita guiada a Machu Picchu", True),
        ("City Tour Cusco", True),
        ("Tour Valle Sagrado", False),
    ],
    "Aventura Valle Sagrado": [
        ("Tour Valle Sagrado", True),
        ("City Tour Cusco", True),
        ("Visita guiada a Machu Picchu", False),
    ],
    "Arequipa Cultural": [
        ("Visita al Monasterio de Santa Catalina", True),
        ("Tour gastronómico arequipeño", False),
    ],
    "Aventura Cañón del Colca": [
        ("Excursión al Cañón del Colca", True),
        ("Visita al Monasterio de Santa Catalina", False),
    ],
    "Paracas Marina": [
        ("Tour Islas Ballestas", True),
        ("Recorrido Reserva Nacional de Paracas", False),
        ("Experiencia gastronómica marina", False),
    ],
    "Ica y Huacachina": [
        ("Visita al oasis de Huacachina", True),
        ("Tour de bodegas vitivinícolas", False),
        ("Ruta cultural de Ica", True),
    ],
    "Tarapoto Natural": [
        ("Visita a las cataratas de Ahuashiyacu", True),
        ("Tour de naturaleza amazónica", True),
        ("Visita a Laguna Azul", False),
    ],
    "Tarapoto Aventura": [
        ("Visita a Laguna Azul", True),
        ("Tour de naturaleza amazónica", True),
        ("Visita a las cataratas de Ahuashiyacu", False),
    ],
}


def seed_package_activities(db: Session):
    total_added = 0

    for package_name, activities in PACKAGE_ACTIVITIES.items():

        package = (
            db.query(Package)
            .filter(Package.name == package_name)
            .first()
        )

        if not package:
            raise ValueError(f"No existe el paquete: {package_name}")

        for activity_name, is_included in activities:

            activity = (
                db.query(Activity)
                .filter(
                    Activity.name == activity_name,
                    Activity.destination_id == package.destination_id
                )
                .first()
            )

            if not activity:
                raise ValueError(
                    f"No existe la actividad: {activity_name}"
                )

            existing = (
                db.query(PackageActivity)
                .filter(
                    PackageActivity.package_id == package.id,
                    PackageActivity.activity_id == activity.id
                )
                .first()
            )

            if existing:
                print(f"Ya existe: {package_name} -> {activity_name}")
                continue

            relation = PackageActivity(
                package_id=package.id,
                activity_id=activity.id,
                is_included=is_included,
                display_order=len(activities) - activities.index(
                    (activity_name, is_included)
                )
            )

            db.add(relation)
            total_added += 1

            tipo = "Incluida" if is_included else "Adicional"

            print(f"{tipo}: {package_name} -> {activity_name}")

    db.commit()

    print(f"\nRelaciones nuevas registradas: {total_added}")


def main():
    db = SessionLocal()

    try:
        seed_package_activities(db)
        print("Relación de paquetes y actividades finalizada.")

    except Exception as error:
        db.rollback()
        print(f"Error: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
