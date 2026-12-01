
from app.database import SessionLocal
from app.models import IoTDevice, SensorReading, Destination


def verificar_iot():
    db = SessionLocal()

    try:
        devices = (
            db.query(IoTDevice)
            .order_by(IoTDevice.id)
            .all()
        )

        print("\n===== DISPOSITIVOS IOT =====\n")

        for device in devices:
            destination = db.query(Destination).filter(
                Destination.id == device.destination_id
            ).first()

            readings = (
                db.query(SensorReading)
                .filter(SensorReading.device_id == device.id)
                .order_by(SensorReading.id)
                .all()
            )

            print(f"ID: {device.id}")
            print(f"Dispositivo: {device.device_name}")
            print(f"Tipo: {device.device_type}")
            print(
                f"Destino: {destination.name}"
                if destination else "Destino: No encontrado"
            )
            print(f"Activo: {device.is_active}")
            print(f"Cantidad de lecturas: {len(readings)}")

            print("\nLecturas registradas:")

            for reading in readings:
                print(
                    f"  {reading.reading_type}: "
                    f"{reading.reading_value} {reading.unit}"
                )

            print("-" * 50)

        total_readings = db.query(SensorReading).count()

        print(f"\nTotal de dispositivos: {len(devices)}")
        print(f"Total de lecturas: {total_readings}")

    finally:
        db.close()


if __name__ == "__main__":
    verificar_iot()
