
from app.database import SessionLocal
from app.models import Quote, QuoteItem, TravelRequest

db = SessionLocal()

try:
    quotes = db.query(Quote).order_by(Quote.id).all()

    for quote in quotes:
        request = db.query(TravelRequest).filter(
            TravelRequest.id == quote.travel_request_id
        ).first()

        items = db.query(QuoteItem).filter(
            QuoteItem.quote_id == quote.id
        ).all()

        print("\n" + "=" * 60)
        print(f"Cotización: {quote.quote_number}")
        print(f"Solicitud: {quote.travel_request_id}")
        print(f"Viajeros: {request.travelers}")
        print(f"Subtotal: S/ {quote.subtotal}")
        print(f"Descuento: S/ {quote.discount}")
        print(f"Total: S/ {quote.total}")
        print("DETALLE:")

        for item in items:
            tipo = "Incluida" if item.is_included else "Adicional"
            print(
                f" - {item.description} | "
                f"{tipo} | "
                f"Cantidad: {item.quantity} | "
                f"Subtotal: S/ {item.subtotal}"
            )

        print(f"Total de conceptos: {len(items)}")

    print("\nTotal de cotizaciones:", len(quotes))

finally:
    db.close()
