
from decimal import Decimal

from app.services.quote_service import calcular_cotizacion


resultado = calcular_cotizacion(
    precio_paquete=Decimal("1850.00"),
    cantidad_viajeros=2,
    actividades_adicionales=[
        Decimal("180.00")
    ]
)

print("VERIFICACIÓN DEL CÁLCULO DE COTIZACIÓN")
print("---------------------------------------")

for concepto, importe in resultado.items():
    print(f"{concepto}: S/ {importe:.2f}")

print("---------------------------------------")
print("Verificación completada.")
