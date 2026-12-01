
from google import genai

from app.core.config import settings


def generar_texto_gemini(prompt: str) -> str:
    """
    Envía un prompt a Gemini y devuelve su respuesta.
    """

    if not settings.GEMINI_API_KEY:
        raise ValueError(
            "La API Key de Gemini no está configurada."
        )

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        raise ValueError(
            "Gemini no devolvió una respuesta."
        )

    return response.text.strip()
