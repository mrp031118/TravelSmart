
from app.database import SessionLocal
from app.models import Conversation, Message, Customer


def verificar_conversations():
    db = SessionLocal()

    try:
        conversations = (
            db.query(Conversation)
            .order_by(Conversation.id)
            .all()
        )

        print("\n===== CONVERSACIONES Y MENSAJES =====\n")

        for conversation in conversations:
            customer = db.query(Customer).filter(
                Customer.id == conversation.customer_id
            ).first()

            messages = db.query(Message).filter(
                Message.conversation_id == conversation.id
            ).order_by(Message.id).all()

            print(f"Sesión: {conversation.session_id}")
            print(
                f"Cliente: {customer.first_name} {customer.last_name}"
                if customer else "Cliente: No encontrado"
            )
            print(f"Estado: {conversation.status}")
            print(f"Cantidad de mensajes: {len(messages)}")

            for message in messages:
                print(f"  [{message.role}] {message.content}")

            print("-" * 60)

        total_messages = db.query(Message).count()

        print(f"\nTotal de conversaciones: {len(conversations)}")
        print(f"Total de mensajes: {total_messages}")

    finally:
        db.close()


if __name__ == "__main__":
    verificar_conversations()
