
from app.database import Base, engine
from app import models

def create_tables():
    print("Creando tablas en PostgreSQL...")

    Base.metadata.create_all(bind=engine)

    print("¡Proceso finalizado!")
    print(f"Total de tablas registradas: {len(Base.metadata.tables)}")

    for table_name in Base.metadata.tables.keys():
        print(f" - {table_name}")


if __name__ == "__main__":
    create_tables()
