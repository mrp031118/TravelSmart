from app.database import SessionLocal
from app.models import PricingRule


def verificar_pricing_rules():
    db = SessionLocal()

    try:
        rules = db.query(PricingRule).order_by(PricingRule.id).all()

        print("\n===== REGLAS DE PRECIOS =====\n")

        for rule in rules:
            print(f"ID: {rule.id}")
            print(f"Nombre: {rule.name}")
            print(f"Tipo: {rule.rule_type}")
            print(f"Valor: {rule.value} {rule.currency}")
            print(f"Activa: {rule.is_active}")
            print("-" * 40)

        print(f"\nTotal de reglas: {len(rules)}")

    finally:
        db.close()


if __name__ == "__main__":
    verificar_pricing_rules()