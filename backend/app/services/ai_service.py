from app.core.config import settings
from sqlalchemy.orm import Session
from app.models.quote_item import QuoteItem
from app.models.quote import Quote
from app.models.travel_request import TravelRequest
from app.models.package import Package
from app.models.activity import Activity
from app.schemas.itinerary import ItineraryDay
from app.schemas.itinerary import ItineraryCreate
from app.services.itinerary_service import crear_itinerario
from app.models.itineraries import Itinerary
from decimal import Decimal
import json
from app.services.gemini_service import generar_texto_gemini

from app.models.destination import Destination
from app.schemas.ai import (
    RecommendedPackage,
    TravelRecommendationRequest,
    TravelRecommendationResponse
)

def obtener_modo_ia():
    if settings.GEMINI_API_KEY:
        return "gemini"
    return "simulated"


def obtener_estado_ia():
    modo = obtener_modo_ia()

    return {
        "available": True,
        "mode": modo,
        "model": (
            settings.GEMINI_MODEL
            if modo == "gemini"
            else None
        ),
        "message": (
            "Gemini está configurado."
            if modo == "gemini"
            else "TravelSmart AI funciona en modo simulado."
        )
    }

def generar_razones_con_gemini(
    recomendaciones: list[RecommendedPackage],
    datos: TravelRecommendationRequest
):
    if not recomendaciones or not settings.GEMINI_API_KEY:
        return

    paquetes = [
        {
            "package_id": paquete.package_id,
            "name": paquete.package_name,
            "destination": paquete.destination_name,
            "description": paquete.description,
            "duration_days": paquete.duration_days,
            "price_per_person": paquete.price_per_person,
            "estimated_total": paquete.estimated_total,
            "currency": paquete.currency
        }
        for paquete in recomendaciones
    ]

    prompt = f"""
    Eres un asistente especializado en recomendaciones turísticas.

    Analiza los siguientes paquetes turísticos y genera una
    explicación breve y personalizada para cada uno.

    Criterios del viajero:
    - Destino solicitado: {datos.destination or "Sin preferencia"}
    - Presupuesto total: {datos.budget or "No especificado"}
    - Número de viajeros: {datos.travelers}
    - Preferencias: {datos.preferences or "Sin preferencias"}

    Paquetes disponibles:
    {json.dumps(paquetes, ensure_ascii=False)}

    Reglas:
    1. Utiliza exclusivamente la información proporcionada.
    2. No inventes actividades, servicios ni características.
    3. No modifiques precios ni duraciones.
    4. Explica brevemente por qué cada paquete puede ser adecuado.
    5. Devuelve únicamente un JSON válido con esta estructura:

    {{
        "reasons": [
            {{
                "package_id": 1,
                "reason": "Explicación breve"
            }}
        ]
    }}
    """

    try:
        respuesta = generar_texto_gemini(prompt)

        respuesta = respuesta.strip()

        if respuesta.startswith("```"):
            respuesta = respuesta.replace("```json", "", 1)
            respuesta = respuesta.replace("```", "").strip()

        resultado = json.loads(respuesta)

        razones = {
            item["package_id"]: item["reason"]
            for item in resultado.get("reasons", [])
            if isinstance(item.get("reason"), str)
        }

        for paquete in recomendaciones:
            razon = razones.get(paquete.package_id)

            if razon:
                paquete.reason = razon

    except Exception:
        # Si Gemini falla, se conservan las explicaciones locales.
        pass

def validar_cotizacion_para_itinerario(
    db: Session,
    quote_id: int
):
    cotizacion = (
        db.query(Quote)
        .filter(Quote.id == quote_id)
        .first()
    )

    if not cotizacion:
        raise ValueError("La cotización no existe.")

    if cotizacion.status != "accepted":
        raise ValueError(
            "Solo se pueden generar itinerarios "
            "con cotizaciones aceptadas."
        )

    return cotizacion

def validar_solicitud_de_viaje(
    db: Session,
    cotizacion: Quote
):
    solicitud = (
        db.query(TravelRequest)
        .filter(
            TravelRequest.id == cotizacion.travel_request_id
        )
        .first()
    )

    if not solicitud:
        raise ValueError(
            "No se encontró la solicitud de viaje asociada."
        )

    if not solicitud.travel_date or not solicitud.return_date:
        raise ValueError(
            "La solicitud debe tener fechas de viaje definidas."
        )

    if solicitud.return_date <= solicitud.travel_date:
        raise ValueError(
            "La fecha de retorno debe ser posterior "
            "a la fecha de viaje."
        )

    if not solicitud.travelers or solicitud.travelers < 1:
        raise ValueError(
            "La cantidad de viajeros no es válida."
        )

    return solicitud

def obtener_servicios_contratados(
    db: Session,
    quote_id: int
):
    servicios = (
        db.query(QuoteItem)
        .filter(
            QuoteItem.quote_id == quote_id,
            QuoteItem.item_type == "activity"
        )
        .order_by(QuoteItem.id.asc())
        .all()
    )

    return servicios

def obtener_paquete_cotizacion(
    db: Session,
    cotizacion: Quote
):
    item_paquete = (
        db.query(QuoteItem)
        .filter(
            QuoteItem.quote_id == cotizacion.id,
            QuoteItem.item_type == "package"
        )
        .first()
    )

    if not item_paquete:
        raise ValueError(
            "La cotización no contiene un paquete turístico."
        )

    paquete = (
        db.query(Package)
        .filter(Package.id == item_paquete.reference_id)
        .first()
    )

    if not paquete:
        raise ValueError(
            "No se encontró el paquete turístico asociado."
        )

    return paquete

def obtener_detalles_actividades(
    db: Session,
    servicios: list[QuoteItem]
):
    actividades = []

    for servicio in servicios:
        actividad = (
            db.query(Activity)
            .filter(Activity.id == servicio.reference_id)
            .first()
        )

        if not actividad:
            raise ValueError(
                f"No se encontró la actividad: {servicio.description}"
            )

        actividades.append({
            "id": actividad.id,
            "name": actividad.name,
            "description": actividad.description,
            "duration_hours": float(actividad.duration_hours)
        })

    return actividades

def distribuir_actividades_por_dia(
    solicitud: TravelRequest,
    paquete: Package,
    actividades: list[dict]
):
    total_dias = (
        solicitud.return_date - solicitud.travel_date
    ).days

    if total_dias < 1:
        raise ValueError("La duración del viaje no es válida.")

    itinerario = []

    for numero in range(1, total_dias + 1):
        itinerario.append(
            ItineraryDay(
                day=numero,
                title=f"Día {numero} - {paquete.name}",
                activities=[]
            )
        )

    for indice, actividad in enumerate(actividades):
        dia = indice % total_dias

        itinerario[dia].activities.append(
            f"{actividad['name']}: "
            f"{actividad['description']} "
            f"(Duración: {actividad['duration_hours']} horas)"
        )

    return itinerario


def generar_detalles_itinerario_gemini(
    solicitud: TravelRequest,
    paquete: Package,
    actividades: list[dict],
    total_dias: int
):
    actividades_prompt = [
        {
            "id": actividad["id"],
            "name": actividad["name"],
            "description": actividad["description"],
            "duration_hours": actividad["duration_hours"]
        }
        for actividad in actividades
    ]

    prompt = f"""
    Eres un planificador profesional de viajes.

    Debes organizar las actividades contratadas por el viajero
    en un itinerario turístico de varios días.

    INFORMACIÓN DEL VIAJE:
    - Destino: {paquete.destination.name}
    - Paquete: {paquete.name}
    - Descripción: {paquete.description or "No especificada"}
    - Fecha de inicio: {solicitud.travel_date}
    - Fecha de retorno: {solicitud.return_date}
    - Cantidad de días: {total_dias}

    ACTIVIDADES CONTRATADAS:
    {json.dumps(actividades_prompt, ensure_ascii=False)}

    REGLAS OBLIGATORIAS:
    1. Devuelve exactamente {total_dias} días.
    2. Numera los días consecutivamente desde el 1.
    3. Organiza las actividades de manera lógica.
    4. Utiliza exclusivamente los ID de las actividades proporcionadas.
    5. Cada actividad debe aparecer exactamente una vez.
    6. No inventes actividades, servicios ni lugares.
    7. Puedes crear títulos descriptivos para cada día.
    8. No modifiques la información de las actividades.

    RESPONDE ÚNICAMENTE CON JSON VÁLIDO:

    {{
        "days": [
            {{
                "day": 1,
                "title": "Título del primer día",
                "activity_ids": [1, 2]
            }}
        ]
    }}
    """

    respuesta = generar_texto_gemini(prompt).strip()

    if respuesta.startswith("```"):
        respuesta = respuesta.replace("```json", "", 1)
        respuesta = respuesta.replace("```", "").strip()

    resultado = json.loads(respuesta)

    dias = resultado.get("days")

    if not isinstance(dias, list) or len(dias) != total_dias:
        raise ValueError("Gemini devolvió una cantidad incorrecta de días.")

    actividades_por_id = {
        actividad["id"]: actividad
        for actividad in actividades
    }

    ids_utilizados = []
    itinerario = []

    for indice, dia in enumerate(dias, start=1):

        if not isinstance(dia, dict):
            raise ValueError("Formato de día inválido.")

        if dia.get("day") != indice:
            raise ValueError("La numeración de los días es incorrecta.")

        titulo = dia.get("title")
        ids = dia.get("activity_ids")

        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError("Gemini devolvió un título inválido.")

        if not isinstance(ids, list):
            raise ValueError("La lista de actividades es inválida.")

        actividades_dia = []

        for actividad_id in ids:

            if isinstance(actividad_id, bool) or not isinstance(
                actividad_id, int
            ):
                raise ValueError("Se recibió un ID de actividad inválido.")

            if actividad_id not in actividades_por_id:
                raise ValueError("Gemini incluyó una actividad no contratada.")

            if actividad_id in ids_utilizados:
                raise ValueError("Gemini duplicó una actividad.")

            ids_utilizados.append(actividad_id)

            actividad = actividades_por_id[actividad_id]

            actividades_dia.append(
                f"{actividad['name']}: "
                f"{actividad['description']} "
                f"(Duración: {actividad['duration_hours']} horas)"
            )

        itinerario.append(
            ItineraryDay(
                day=indice,
                title=titulo.strip(),
                activities=actividades_dia
            )
        )

    if set(ids_utilizados) != set(actividades_por_id.keys()):
        raise ValueError("Gemini omitió actividades contratadas.")

    return itinerario


def generar_itinerario(
    db: Session,
    quote_id: int
):
    # 1. Validar la cotización
    cotizacion = validar_cotizacion_para_itinerario(
        db,
        quote_id
    )

    # 2. Comprobar que no exista otro itinerario
    validar_itinerario_no_existente(
        db,
        cotizacion.id
    )

    # 3. Obtener la solicitud de viaje
    solicitud = validar_solicitud_de_viaje(
        db,
        cotizacion
    )

    # 4. Obtener el paquete contratado
    paquete = obtener_paquete_cotizacion(
        db,
        cotizacion
    )

    # 5. Obtener las actividades contratadas
    servicios = obtener_servicios_contratados(
        db,
        cotizacion.id
    )

    actividades = obtener_detalles_actividades(
        db,
        servicios
    )

    total_dias = (
        solicitud.return_date - solicitud.travel_date
    ).days

    # 6. Intentar generar el itinerario con Gemini
    modo_generacion = "simulated"

    if settings.GEMINI_API_KEY and actividades:
        try:
            detalles = generar_detalles_itinerario_gemini(
                solicitud,
                paquete,
                actividades,
                total_dias
            )

            modo_generacion = "gemini"

        except Exception:
            # Si Gemini falla, utilizar la distribución local.
            detalles = distribuir_actividades_por_dia(
                solicitud,
                paquete,
                actividades
            )

    else:
        detalles = distribuir_actividades_por_dia(
            solicitud,
            paquete,
            actividades
        )

    # 7. Preparar el itinerario
    datos = ItineraryCreate(
        travel_request_id=solicitud.id,
        quote_id=cotizacion.id,
        title=f"Itinerario turístico - {paquete.name}",
        description=paquete.description,
        itinerary_details=detalles
    )

    # 8. Guardar en PostgreSQL
    itinerario = crear_itinerario(db, datos)

    return itinerario, modo_generacion


def generar_itinerario_simulado(
    db: Session,
    quote_id: int
):
    itinerario, _ = generar_itinerario(db, quote_id)
    return itinerario


def validar_itinerario_no_existente(
    db: Session,
    quote_id: int
):
    itinerario = (
        db.query(Itinerary)
        .filter(Itinerary.quote_id == quote_id)
        .first()
    )

    if itinerario:
        raise ValueError(
            "Esta cotización ya tiene un itinerario generado."
        )


def recomendar_paquetes(
    db: Session,
    datos: TravelRecommendationRequest
):
    # Consultar paquetes activos con sus destinos activos
    consulta = (
        db.query(Package)
        .join(Destination, Package.destination_id == Destination.id)
        .filter(
            Package.is_active == True,
            Destination.is_active == True
        )
    )

    # Filtrar por destino si el usuario lo indicó
    if datos.destination:
        consulta = consulta.filter(
            Destination.name.ilike(f"%{datos.destination.strip()}%")
        )

    paquetes = consulta.order_by(Package.base_price_per_person.asc()).all()

    recomendaciones = []

    for paquete in paquetes:
        # Verificar capacidad del grupo
        if (
            paquete.max_group_size is not None
            and datos.travelers > paquete.max_group_size
        ):
            continue

        # Calcular el costo total con Decimal
        precio_persona = Decimal(str(paquete.base_price_per_person))
        total_estimado = precio_persona * datos.travelers

        # Filtrar por presupuesto total
        if datos.budget is not None:
            presupuesto = Decimal(str(datos.budget))

            if total_estimado > presupuesto:
                continue

        # Preparar una explicación basada en datos reales
        razon = (
            f"Paquete de {paquete.duration_days} días "
            f"en {paquete.destination.name}, "
            f"con un costo estimado de "
            f"{paquete.currency} {total_estimado:.2f} "
            f"para {datos.travelers} viajero(s)."
        )

        recomendaciones.append(
            RecommendedPackage(
                package_id=paquete.id,
                package_name=paquete.name,
                destination_name=paquete.destination.name,
                description=paquete.description or "",
                duration_days=paquete.duration_days,
                price_per_person=float(precio_persona),
                estimated_total=float(total_estimado),
                currency=paquete.currency,
                reason=razon
            )
        )

    generar_razones_con_gemini(
        recomendaciones,
        datos
    )
        
    return TravelRecommendationResponse(
        mode=obtener_modo_ia(),
        message=(
            "Se encontraron paquetes que coinciden con tus criterios."
            if recomendaciones
            else "No se encontraron paquetes que coincidan con tus criterios."
        ),
        recommendations=recomendaciones
    )
