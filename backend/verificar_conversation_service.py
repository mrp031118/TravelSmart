from app.database import SessionLocal
from app.services.conversation_service import (
    crear_conversacion,
    agregar_mensaje,
    obtener_conversacion,
    listar_conversaciones
)

db = SessionLocal()

try:
    # 1. Crear conversación para el cliente 1
    conversacion = crear_conversacion(
        db=db,
        customer_id=1
    )

    print("\nCONVERSACIÓN CREADA")
    print("ID:", conversacion.id)
    print("Sesión:", conversacion.session_id)
    print("Estado:", conversacion.status)

    # 2. Registrar mensaje del usuario
    agregar_mensaje(
        db=db,
        conversation_id=conversacion.id,
        role="user",
        content="Quiero viajar a Cusco"
    )

    # 3. Registrar respuesta del asistente
    agregar_mensaje(
        db=db,
        conversation_id=conversacion.id,
        role="assistant",
        content="¡Excelente! Tenemos paquetes turísticos disponibles para Cusco."
    )

    # 4. Consultar conversación completa
    resultado = obtener_conversacion(
        db=db,
        conversation_id=conversacion.id
    )

    print("\nHISTORIAL DE MENSAJES")

    for mensaje in resultado.messages:
        print(f"{mensaje.role}: {mensaje.content}")

    # 5. Listar conversaciones
    conversaciones = listar_conversaciones(db)

    print("\nTOTAL DE CONVERSACIONES:", len(conversaciones))

    print("\nServicio verificado correctamente.")

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()