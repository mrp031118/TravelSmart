
from app.database import SessionLocal
from app.models import Package, Activity, PackageActivity

db = SessionLocal()

try:
    rows = (
        db.query(
            Package.name,
            Activity.name,
            PackageActivity.is_included
        )
        .join(
            PackageActivity,
            Package.id == PackageActivity.package_id
        )
        .join(
            Activity,
            Activity.id == PackageActivity.activity_id
        )
        .order_by(
            Package.id,
            PackageActivity.display_order.desc()
        )
        .all()
    )

    for package_name, activity_name, included in rows:
        status = "Incluida" if included else "Adicional"
        print(f"{package_name} | {activity_name} | {status}")

    print("\nTotal de relaciones:", len(rows))

finally:
    db.close()
