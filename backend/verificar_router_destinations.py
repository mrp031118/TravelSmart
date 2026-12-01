
from app.routers.destinations import router

print("Router de destinos cargado correctamente.")
print("Prefijo:", router.prefix)
print("Etiqueta:", router.tags)

print("\nRutas registradas:")

for ruta in router.routes:
    print("-", ruta.path, ruta.methods)
