
from datetime import date

from app.database import SessionLocal
from app.models import PricingRule


PRICING_RULES = [
    {
        "name": "Descuento por grupo",
        "description": "Descuento del 10% para grupos de 5 o más viajeros.",
        "rule_type": "percentage",
        "value": 10.00,
        "currency": "PEN",
        "valid_from": date(2027, 1, 1),
        "valid_until": date(2027, 12, 31)
    },
    {
        "name": "Reserva anticipada",
        "description": "Descuento del 5% para solicitudes realizadas con anticipación.",
        "rule_type": "percentage",
        "value": 5.00,
        "currency": "PEN",
        "valid_from": date(2027, 1, 1),
        "valid_until": date(2027, 12, 31)
    },
    {
        "name": "Temporada baja",
        "description": "Descuento promocional del 8% durante temporada baja.",
        "rule_type": "percentage",
        "value": 8.00,
        "currency": "PEN",
        "valid_from": date(2027, 1, 1),
        "valid_until": date(2027, 12, 31)
    },
    {
        "name": "Descuento por monto mínimo",
        "description": "Descuento fijo de S/ 100 para cotizaciones que cumplan las condiciones comerciales.",
        "rule_type": "fixed",
        "value": 100.00,
        "currency": "PEN",
        "valid_from": date(2027, 1, 1),
        "valid_until": date(2027, 12, 31)
    },
    {
        "name": "Promoción de bienvenida",
        "description": "Descuento del 5% para clientes nuevos.",
        "rule_type": "percentage",
        "value": 5.00,
        "currency": "PEN",
        "valid_from": date(2027, 1, 1),
        "valid_until": date(2027, 12, 31)
    }
]


def seed_pricing_rules():
    db = SessionLocal()

    try:
        inserted = 0

        for data in PRICING_RULES:
            existing = db.query(PricingRule).filter(
                PricingRule.name == data["name"]
            ).first()

            if existing:
                print(f"Ya existe: {data['name']}")
                continue

            rule = PricingRule(
                **data,
                is_active=True
            )

            db.add(rule)
            inserted += 1

            print(f"Agregada: {data['name']}")

        db.commit()

        print("\nReglas nuevas registradas:", inserted)
        print("Carga de reglas de precios finalizada.")

    except Exception as e:
        db.rollback()
        print("Error al registrar reglas:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_pricing_rules()
