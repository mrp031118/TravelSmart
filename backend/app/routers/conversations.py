from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationDetailResponse,
    MessageCreate,
    MessageResponse
)

from app.services.conversation_service import (
    crear_conversacion,
    agregar_mensaje,
    obtener_conversacion,
    listar_conversaciones
)

router = APIRouter(
    prefix="/conversations",
    tags=["Conversaciones"]
)


# Crear conversación
@router.post("/", response_model=ConversationResponse, status_code=201)
def crear(datos: ConversationCreate, db: Session = Depends(get_db)):
    try:
        return crear_conversacion(
            db=db,
            customer_id=datos.customer_id
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Listar conversaciones
@router.get("/", response_model=list[ConversationResponse])
def listar(db: Session = Depends(get_db)):
    return listar_conversaciones(db)


# Consultar conversación e historial
@router.get("/{conversation_id}", response_model=ConversationDetailResponse)
def obtener(conversation_id: int, db: Session = Depends(get_db)):
    conversacion = obtener_conversacion(db, conversation_id)

    if not conversacion:
        raise HTTPException(
            status_code=404,
            detail="Conversación no encontrada."
        )

    return conversacion


# Agregar mensaje a una conversación
@router.post("/{conversation_id}/messages/", response_model=MessageResponse, status_code=201)
def agregar(
    conversation_id: int,
    datos: MessageCreate,
    db: Session = Depends(get_db)
):
    try:
        return agregar_mensaje(
            db=db,
            conversation_id=conversation_id,
            role=datos.role,
            content=datos.content
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))