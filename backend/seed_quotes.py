
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.database import SessionLocal
from app.models import (
    TravelRequest,
    Package,
    Activity,
    PackageActivity,
    Quote,
    QuoteItem
)


QUOTE_CONFIG = [
    (1, "Cusco Clásico", ["Tour Valle Sagrado"]),
    (2, "Arequipa Cultural", ["Tour gastronómico arequipeño"]),
    (3, "Paracas Marina", [
        "Recorrido Reserva Nacional de Paracas",
        "Experiencia gastronómica marina"
    ]),
    (4, "Ica y Huacachina", ["Tour de bodegas vitivinícolas"]),
    (5, "Tarapoto Natural", ["Visita a Laguna Azul"]),
    (6, "Aventura Cañón del Colca", [
        "Visita al Monasterio de Santa Catalina"
    ]),
    (7, "Aventura Valle Sagrado", [
        "Visita guiada a Machu Picchu"
    ]),
    (8, "Ica y Huacachina", ["Tour de bodegas vitivinícolas"]),
    (9, "Paracas Marina", [
        "Recorrido Reserva Nacional de Paracas"
    ]),
    (10, "Tarapoto Aventura", [
        "Visita a las cataratas de Ahuashiyacu"
    ])
]


def seed_quotes():
    db = SessionLocal()

    try:
        inserted = 0

        for request_id, package_name, additional_activities in QUOTE_CONFIG:

            quote_number = f"TS-COT-{request_id:04d}"

            existing = db.query(Quote).filter(
                Quote.quote_number == quote_number
            ).first()

            if existing:
                print(f"Ya existe: {quote_number}")
                continue

            travel_request = db.query(TravelRequest).filter(
                TravelRequest.id == request_id
            ).first()

            package = db.query(Package).filter(
                Package.name == package_name
            ).first()

            if not travel_request or not package:
                raise ValueError(
                    f"No se encontró la solicitud {request_id} "
                    f"o el paquete {package_name}"
                )

            travelers = travel_request.travelers

            # Precio del paquete
            package_price = Decimal(
                str(package.base_price_per_person)
            )

            package_subtotal = package_price * travelers

            subtotal = package_subtotal

            quote_items = []

            # Detalle del paquete
            quote_items.append({
                "item_type": "package",
                "reference_id": package.id,
                "description": package.name,
                "quantity": travelers,
                "unit_price": package_price,
                "subtotal": package_subtotal,
                "is_included": False
            })

            # Actividades incluidas en el paquete
            included_activities = (
                db.query(Activity, PackageActivity)
                .join(
                    PackageActivity,
                    Activity.id == PackageActivity.activity_id
                )
                .filter(
                    PackageActivity.package_id == package.id,
                    PackageActivity.is_included == True
                )
                .all()
            )

            for activity, relation in included_activities:
                quote_items.append({
                    "item_type": "activity",
                    "reference_id": activity.id,
                    "description": activity.name,
                    "quantity": travelers,
                    "unit_price": Decimal("0.00"),
                    "subtotal": Decimal("0.00"),
                    "is_included": True
                })

            # Actividades adicionales
            for activity_name in additional_activities:

                activity = db.query(Activity).filter(
                    Activity.name == activity_name,
                    Activity.destination_id == package.destination_id
                ).first()

                if not activity:
                    raise ValueError(
                        f"No se encontró la actividad: {activity_name}"
                    )

                activity_price = Decimal(
                    str(activity.price_per_person)
                )

                activity_subtotal = activity_price * travelers

                subtotal += activity_subtotal

                quote_items.append({
                    "item_type": "activity",
                    "reference_id": activity.id,
                    "description": activity.name,
                    "quantity": travelers,
                    "unit_price": activity_price,
                    "subtotal": activity_subtotal,
                    "is_included": False
                })

            discount = Decimal("0.00")
            total = subtotal - discount

            # Crear cotización
            quote = Quote(
                travel_request_id=travel_request.id,
                quote_number=quote_number,
                subtotal=subtotal,
                discount=discount,
                total=total,
                currency="PEN",
                status="draft",
                valid_until=datetime.now(timezone.utc)
                + timedelta(days=7)
            )

            db.add(quote)
            db.flush()

            # Registrar detalle de cotización
            for item_data in quote_items:
                item = QuoteItem(
                    quote_id=quote.id,
                    **item_data
                )
                db.add(item)

            inserted += 1

            print(
                f"Registrada: {quote_number} | "
                f"{package.name} | "
                f"Viajeros: {travelers} | "
                f"Total: S/ {total}"
            )

        db.commit()

        print("\nCotizaciones nuevas registradas:", inserted)
        print("Carga de cotizaciones finalizada.")

    except Exception as e:
        db.rollback()
        print("Error al registrar cotizaciones:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_quotes()
