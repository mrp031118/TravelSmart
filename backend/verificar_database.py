
from app.database import engine, SessionLocal, get_db
from sqlalchemy import text

# Verificar conexión
with engine.connect() as connection:
    resultado = connection.execute(text("SELECT 1"))
    print("Conexión PostgreSQL:", resultado.scalar())

# Verificar sesiones
db = SessionLocal()

try:
    resultado = db.execute(text("SELECT current_database()"))
    print("Base de datos:", resultado.scalar())
finally:
    db.close()

print("Dependencia get_db:", callable(get_db))
print("Verificación completada.")
