
from app.database import SessionLocal
from app.schemas.quote import QuoteCreate
from app.services.quote_service import crear_cotizacion
from app.models.quote_item import QuoteItem

db = SessionLocal()

try:
    print("VERIFICACIÓN DEL GUARDADO DE COTIZACIÓN")
    print("----------------------------------------")

    datos = QuoteCreate(
        travel_request_id=11,
        package_id=1,
        additional_activities=[
            {"activity_id": 2}
        ]
    )

    cotizacion = crear_cotizacion(db, datos)

    print(f"\nNúmero: {cotizacion.quote_number}")
    print(f"ID: {cotizacion.id}")
    print(f"Subtotal: S/ {cotizacion.subtotal:.2f}")
    print(f"Descuento: S/ {cotizacion.discount:.2f}")
    print(f"Total: S/ {cotizacion.total:.2f}")
    print(f"Estado: {cotizacion.status}")
    print(f"Válida hasta: {cotizacion.valid_until}")

    conceptos = (
        db.query(QuoteItem)
        .filter(QuoteItem.quote_id == cotizacion.id)
        .all()
    )

    print("\nCONCEPTOS REGISTRADOS:")

    for concepto in conceptos:
        print(
            f"- {concepto.description} | "
            f"Cantidad: {concepto.quantity} | "
            f"Subtotal: S/ {concepto.subtotal:.2f} | "
            f"Incluido: {concepto.is_included}"
        )

    print(f"\nTotal de conceptos: {len(conceptos)}")
    print("\nVerificación completada.")

except Exception as error:
    print(f"Error: {error}")

finally:
    db.close()
