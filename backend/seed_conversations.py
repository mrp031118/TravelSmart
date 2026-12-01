
from app.database import SessionLocal
from app.models import Customer, Conversation, Message


CONVERSATIONS = [
    {
        "session_id": "TS-SESSION-0001",
        "customer_email": "carlos.ramirez@example.com",
        "messages": [
            {
                "role": "user",
                "content": "Hola, quisiera información sobre paquetes turísticos a Cusco."
            },
            {
                "role": "assistant",
                "content": "¡Hola! Tenemos paquetes turísticos disponibles para Cusco. ¿Cuántas personas viajarían y qué fechas tienen previstas?"
            }
        ]
    },
    {
        "session_id": "TS-SESSION-0002",
        "customer_email": "lucia.fernandez@example.com",
        "messages": [
            {
                "role": "user",
                "content": "Me gustaría conocer opciones para viajar a Arequipa."
            },
            {
                "role": "assistant",
                "content": "¡Claro! Tenemos opciones como Arequipa Cultural y Aventura Cañón del Colca. ¿Cuál te gustaría conocer?"
            }
        ]
    },
    {
        "session_id": "TS-SESSION-0003",
        "customer_email": "andres.castillo@example.com",
        "messages": [
            {
                "role": "user",
                "content": "Quiero organizar un viaje a Paracas para tres personas."
            },
            {
                "role": "assistant",
                "content": "¡Excelente! Podemos revisar el paquete Paracas Marina y sus actividades disponibles. ¿Qué fechas tienen pensadas?"
            }
        ]
    },
    {
        "session_id": "TS-SESSION-0004",
        "customer_email": "valeria.gonzales@example.com",
        "messages": [
            {
                "role": "user",
                "content": "¿Qué actividades turísticas puedo realizar en Ica?"
            },
            {
                "role": "assistant",
                "content": "En Ica tenemos actividades como la visita al oasis de Huacachina, el tour de bodegas vitivinícolas y la ruta cultural de Ica."
            }
        ]
    },
    {
        "session_id": "TS-SESSION-0005",
        "customer_email": "diego.morales@example.com",
        "messages": [
            {
                "role": "user",
                "content": "Estoy interesado en conocer Tarapoto."
            },
            {
                "role": "assistant",
                "content": "¡Qué buena opción! Tenemos los paquetes Tarapoto Natural y Tarapoto Aventura. ¿Cuántos días te gustaría viajar?"
            }
        ]
    }
]


def seed_conversations():
    db = SessionLocal()

    try:
        conversations_inserted = 0
        messages_inserted = 0

        for data in CONVERSATIONS:
            conversation = db.query(Conversation).filter(
                Conversation.session_id == data["session_id"]
            ).first()

            if conversation:
                print(f"Ya existe la conversación: {data['session_id']}")
                continue

            customer = db.query(Customer).filter(
                Customer.email == data["customer_email"]
            ).first()

            if not customer:
                print(f"No se encontró el cliente: {data['customer_email']}")
                continue

            conversation = Conversation(
                customer_id=customer.id,
                session_id=data["session_id"],
                status="active"
            )

            db.add(conversation)
            db.flush()

            conversations_inserted += 1

            for message_data in data["messages"]:
                message = Message(
                    conversation_id=conversation.id,
                    role=message_data["role"],
                    content=message_data["content"]
                )

                db.add(message)
                messages_inserted += 1

            print(f"Registrada: {data['session_id']}")

        db.commit()

        print("\nCarga finalizada correctamente.")
        print("Conversaciones nuevas:", conversations_inserted)
        print("Mensajes nuevos:", messages_inserted)

    except Exception as e:
        db.rollback()
        print("Error al registrar conversaciones:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_conversations()
