
from app.models.quote import Quote
from app.models.quote_item import QuoteItem

print("Verificando relaciones del módulo Quotes...")

print(
    "Quote -> TravelRequest:",
    hasattr(Quote, "travel_request")
)

print(
    "Quote -> QuoteItem:",
    hasattr(Quote, "items")
)

print(
    "QuoteItem -> Quote:",
    hasattr(QuoteItem, "quote")
)

print("\nVerificación completada.")
