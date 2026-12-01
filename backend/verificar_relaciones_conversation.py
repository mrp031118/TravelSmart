from sqlalchemy.orm import configure_mappers

from app.models.conversations import Conversation
from app.models.messages import Message

configure_mappers()

print(
    "Conversation -> Message:",
    Conversation.messages.property.mapper.class_.__name__
)

print(
    "Message -> Conversation:",
    Message.conversation.property.mapper.class_.__name__
)

print("\nRelaciones configuradas correctamente.")