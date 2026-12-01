
from app.routers.packages import router

print("Router de paquetes cargado correctamente.")
print("Prefijo:", router.prefix)
print("Etiqueta:", router.tags)

print("\nRutas registradas:")

for ruta in router.routes:
    print("-", ruta.path, ruta.methods)
