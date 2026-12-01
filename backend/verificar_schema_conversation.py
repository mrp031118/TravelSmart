from app.schemas.conversation import (
    MessageCreate,
    MessageResponse,
    ConversationCreate,
    ConversationResponse,
    ConversationDetailResponse
)

mensaje = MessageCreate(
    role="user",
    content="Quiero viajar a Cusco"
)

conversacion = ConversationCreate(
    customer_id=1
)

print("Mensaje:", mensaje.model_dump())
print("Conversación:", conversacion.model_dump())

print("\nEsquemas cargados correctamente.")