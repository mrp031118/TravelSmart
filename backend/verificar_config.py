
from app.core.config import settings

print("===== CONFIGURACIÓN TRAVELSMART AI =====")
print("Nombre:", settings.APP_NAME)
print("Versión:", settings.APP_VERSION)
print("Prefijo API:", settings.API_PREFIX)
print("Modelo OpenAI:", settings.OPENAI_MODEL)
print("Clave OpenAI configurada:", bool(settings.OPENAI_API_KEY))
