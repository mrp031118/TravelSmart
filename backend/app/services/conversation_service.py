import uuid

from sqlalchemy.orm import Session, joinedload

from app.models.conversations import Conversation
from app.models.messages import Message
from app.models.customer import Customer


def crear_conversacion(db: Session, customer_id: int | None = None):
    if customer_id is not None:
        cliente = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if not cliente:
            raise ValueError("El cliente no existe.")

    conversacion = Conversation(
        customer_id=customer_id,
        session_id=str(uuid.uuid4()),
        status="active"
    )

    db.add(conversacion)
    db.commit()
    db.refresh(conversacion)

    return conversacion


def agregar_mensaje(
    db: Session,
    conversation_id: int,
    role: str,
    content: str
):
    conversacion = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversacion:
        raise ValueError("La conversación no existe.")

    if conversacion.status != "active":
        raise ValueError("La conversación no está activa.")

    mensaje = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(mensaje)
    db.commit()
    db.refresh(mensaje)

    return mensaje


def obtener_conversacion(db: Session, conversation_id: int):
    return (
        db.query(Conversation)
        .options(joinedload(Conversation.messages))
        .filter(Conversation.id == conversation_id)
        .first()
    )


def listar_conversaciones(db: Session):
    return (
        db.query(Conversation)
        .order_by(Conversation.id.desc())
        .all()
    )