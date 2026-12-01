
# TravelSmart AI - Diseño de base de datos

## 1. Catálogo turístico

- destinations: destinos turísticos.
- packages: paquetes turísticos.
- activities: actividades disponibles.
- package_activities: relación entre paquetes y actividades.

## 2. Clientes y solicitudes

- customers: información de clientes.
- travel_requests: solicitudes de viaje.

## 3. Cotizaciones

- quotes: cotizaciones generadas.
- quote_items: conceptos incluidos en cada cotización.
- pricing_rules: reglas de cálculo de precios.

## 4. Inteligencia conversacional

- conversations: conversaciones de los usuarios.
- messages: mensajes intercambiados.

## 5. Planificación

- itineraries: itinerarios turísticos generados.

## 6. IoT

- iot_devices: dispositivos IoT registrados.
- sensor_readings: lecturas simuladas de sensores.


## 7. Definición de relaciones

- destinations 1:N packages
- destinations 1:N activities
- packages N:M activities, mediante package_activities

## 8. Consideraciones de diseño

- Los identificadores principales serán BIGINT.
- Los precios utilizarán NUMERIC(10,2).
- La moneda inicial será PEN.
- Los destinos, paquetes y actividades tendrán un campo is_active.
- Las actividades podrán asociarse a varios paquetes.
- package_activities tendrá una clave primaria compuesta.
- Los precios serán procesados por el backend utilizando Decimal.
- Las cotizaciones conservarán sus propios valores históricos.


## 9. Clientes y solicitudes

### customers

Almacena los datos básicos de los clientes.

- PK: id
- Correo electrónico único cuando esté informado.
- Datos de identificación opcionales.
- created_at y updated_at para auditoría.

### travel_requests

Almacena las solicitudes de viaje.

- PK: id
- FK: customer_id -> customers.id
- FK: destination_id -> destinations.id (nullable)
- Registra fechas, cantidad de viajeros y presupuesto.
- Moneda inicial: PEN.
- Estados: pending, processing, quoted, confirmed, cancelled.
- Una solicitud puede registrarse sin destino definido.

### Relaciones

- customers 1:N travel_requests
- destinations 1:N travel_requests (relación opcional desde travel_requests).


## 10. Cotizaciones

### quotes

- PK: id
- FK: travel_request_id -> travel_requests.id
- quote_number único.
- Almacena subtotal, descuento, total y moneda.
- Una solicitud puede tener varias cotizaciones.
- Estados: draft, generated, accepted, rejected, expired.

### quote_items

- PK: id
- FK: quote_id -> quotes.id
- Tipos: package, activity, extra.
- Almacena descripción y precio histórico.
- reference_id identifica el paquete o actividad de origen.
- No se utiliza una FK convencional para reference_id porque puede apuntar a diferentes tablas.

### pricing_rules

- PK: id
- Almacena reglas comerciales configurables.
- Los cálculos monetarios se realizan en Python con Decimal.
- Las reglas tienen vigencia y estado.

### Relaciones

- travel_requests 1:N quotes
- quotes 1:N quote_items
