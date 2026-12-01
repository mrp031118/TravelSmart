
from app.database import SessionLocal
from app.services.quote_service import generar_numero_cotizacion

db = SessionLocal()

try:
    print("VERIFICACIÓN DEL NÚMERO DE COTIZACIÓN")
    print("--------------------------------------")

    numero = generar_numero_cotizacion(db)

    print(f"Próximo número: {numero}")

    print("--------------------------------------")
    print("Verificación completada.")

finally:
    db.close()
