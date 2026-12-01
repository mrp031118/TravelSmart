
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.travel_request import TravelRequest
from app.models.package import Package
from app.models.package_activity import PackageActivity
from app.models.activity import Activity
from app.schemas.quote import QuoteCreate
from datetime import datetime, timedelta, timezone
from app.models.quote import Quote
from app.models.quote_item import QuoteItem
from app.schemas.quote import CustomQuotePendingResponse

def calcular_cotizacion(
    precio_paquete: Decimal,
    cantidad_viajeros: int,
    actividades_adicionales: list[Decimal]
):
    subtotal_paquete = (
        precio_paquete * cantidad_viajeros
    )

    subtotal_actividades = sum(
        (
            precio * cantidad_viajeros
            for precio in actividades_adicionales
        ),
        Decimal("0.00")
    )

    subtotal = (
        subtotal_paquete + subtotal_actividades
    )

    descuento = Decimal("0.00")
    total = subtotal - descuento

    return {
        "subtotal_paquete": subtotal_paquete,
        "subtotal_actividades": subtotal_actividades,
        "subtotal": subtotal,
        "descuento": descuento,
        "total": total
    }


def obtener_datos_cotizacion(
    db: Session,
    datos: QuoteCreate
):
    # 1. Buscar solicitud de viaje
    solicitud = (
        db.query(TravelRequest)
        .filter(
            TravelRequest.id == datos.travel_request_id
        )
        .first()
    )

    if not solicitud:
        raise ValueError("La solicitud de viaje no existe.")

    # 2. Buscar paquete turístico
    paquete = (
        db.query(Package)
        .filter(
            Package.id == datos.package_id,
            Package.is_active == True
        )
        .first()
    )

    if not paquete:
        raise ValueError(
            "El paquete no existe o está inactivo."
        )

    # 3. Comprobar que el destino coincida
    if (
        solicitud.destination_id is not None
        and solicitud.destination_id != paquete.destination_id
    ):
        raise ValueError(
            "El paquete no corresponde al destino solicitado."
        )

    # 4. Comprobar límite de viajeros
    if (
        paquete.max_group_size is not None
        and solicitud.travelers > paquete.max_group_size
    ):
        raise ValueError(
            "La cantidad de viajeros supera el límite del paquete."
        )

    # 5. Comprobar moneda
    if solicitud.currency != paquete.currency:
        raise ValueError(
            "La moneda de la solicitud y del paquete no coincide."
        )

    actividades_adicionales = []

    # 6. Buscar y validar actividades seleccionadas
    for actividad_solicitada in datos.additional_activities:

        relacion = (
            db.query(PackageActivity)
            .filter(
                PackageActivity.package_id == paquete.id,
                PackageActivity.activity_id
                == actividad_solicitada.activity_id
            )
            .first()
        )

        if not relacion:
            raise ValueError(
                f"La actividad {actividad_solicitada.activity_id} "
                "no pertenece al paquete."
            )

        if relacion.is_included:
            raise ValueError(
                "No puedes seleccionar como adicional "
                "una actividad que ya está incluida."
            )

        actividad = (
            db.query(Activity)
            .filter(
                Activity.id == relacion.activity_id,
                Activity.is_active == True
            )
            .first()
        )

        if not actividad:
            raise ValueError(
                "Una de las actividades seleccionadas "
                "está inactiva."
            )

        if actividad.currency != paquete.currency:
            raise ValueError(
                "La moneda de una actividad no coincide "
                "con la del paquete."
            )

        actividades_adicionales.append(actividad)

    return {
        "solicitud": solicitud,
        "paquete": paquete,
        "actividades_adicionales": actividades_adicionales
    }


def generar_numero_cotizacion(db: Session):
    ultima_cotizacion = (
        db.query(Quote)
        .order_by(Quote.id.desc())
        .first()
    )

    if ultima_cotizacion:
        siguiente_numero = ultima_cotizacion.id + 1
    else:
        siguiente_numero = 1

    return f"TS-COT-{siguiente_numero:04d}"


def crear_cotizacion(db: Session, datos: QuoteCreate):
    try:
        # 1. Obtener y validar los datos desde PostgreSQL
        resultado = obtener_datos_cotizacion(db, datos)

        solicitud = resultado["solicitud"]
        paquete = resultado["paquete"]
        actividades = resultado["actividades_adicionales"]

                # 2. Detectar si el viajero solicita días adicionales
        if solicitud.travel_date and solicitud.return_date:

            dias_solicitados = (
                solicitud.return_date - solicitud.travel_date
            ).days + 1

            dias_paquete = paquete.duration_days

            if dias_solicitados > dias_paquete:
                dias_adicionales = dias_solicitados - dias_paquete

                solicitud.status = "pending_custom_quote"

                db.commit()

                return CustomQuotePendingResponse(
                    travel_request_id=solicitud.id,
                    status="pending_custom_quote",
                    message=(
                        "Tu solicitud requiere una cotización personalizada. "
                        "Los días adicionales deben ser evaluados por un agente turístico."
                    ),
                    package_duration_days=dias_paquete,
                    requested_duration_days=dias_solicitados,
                    additional_days=dias_adicionales
                )

        # 2. Calcular los importes
        calculo = calcular_cotizacion(
            precio_paquete=paquete.base_price_per_person,
            cantidad_viajeros=solicitud.travelers,
            actividades_adicionales=[
                actividad.price_per_person
                for actividad in actividades
            ]
        )

        # 3. Generar número y fecha de vigencia
        numero = generar_numero_cotizacion(db)

        fecha_vigencia = (
            datetime.now(timezone.utc) + timedelta(days=7)
        )

        # 4. Crear cotización principal
        cotizacion = Quote(
            travel_request_id=solicitud.id,
            quote_number=numero,
            subtotal=calculo["subtotal"],
            discount=calculo["descuento"],
            total=calculo["total"],
            currency=paquete.currency,
            status="draft",
            valid_until=fecha_vigencia
        )

        db.add(cotizacion)
        db.flush()

        conceptos = []

        # 5. Registrar el paquete
        conceptos.append(
            QuoteItem(
                quote_id=cotizacion.id,
                item_type="package",
                reference_id=paquete.id,
                description=paquete.name,
                quantity=solicitud.travelers,
                unit_price=paquete.base_price_per_person,
                subtotal=calculo["subtotal_paquete"],
                is_included=False
            )
        )

        # 6. Registrar las actividades incluidas
        for relacion in paquete.package_activities:
            if relacion.is_included:
                actividad = relacion.activity

                conceptos.append(
                    QuoteItem(
                        quote_id=cotizacion.id,
                        item_type="activity",
                        reference_id=actividad.id,
                        description=actividad.name,
                        quantity=solicitud.travelers,
                        unit_price=Decimal("0.00"),
                        subtotal=Decimal("0.00"),
                        is_included=True
                    )
                )

        # 7. Registrar las actividades adicionales
        for actividad in actividades:
            subtotal_actividad = (
                actividad.price_per_person * solicitud.travelers
            )

            conceptos.append(
                QuoteItem(
                    quote_id=cotizacion.id,
                    item_type="activity",
                    reference_id=actividad.id,
                    description=actividad.name,
                    quantity=solicitud.travelers,
                    unit_price=actividad.price_per_person,
                    subtotal=subtotal_actividad,
                    is_included=False
                )
            )

        db.add_all(conceptos)

        # 8. Actualizar el estado de la solicitud
        solicitud.status = "quoted"

        # 9. Guardar todos los cambios
        db.commit()
        db.refresh(cotizacion)

        return cotizacion

    except Exception:
        db.rollback()
        raise
