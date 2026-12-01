
from app.database import SessionLocal
from app.models import Destination, IoTDevice, SensorReading


DEVICE_NAME = "Dispositivo IoT Multisensor - Cusco"

READINGS = [
    {
        "reading_type": "temperature",
        "reading_value": 18.50,
        "unit": "°C"
    },
    {
        "reading_type": "temperature",
        "reading_value": 19.20,
        "unit": "°C"
    },
    {
        "reading_type": "humidity",
        "reading_value": 62.00,
        "unit": "%"
    },
    {
        "reading_type": "humidity",
        "reading_value": 64.00,
        "unit": "%"
    },
    {
        "reading_type": "visitor_count",
        "reading_value": 120.00,
        "unit": "personas"
    },
    {
        "reading_type": "visitor_count",
        "reading_value": 135.00,
        "unit": "personas"
    }
]


def seed_iot():
    db = SessionLocal()

    try:
        destination = db.query(Destination).filter(
            Destination.name == "Cusco"
        ).first()

        if not destination:
            print("No se encontró el destino Cusco.")
            return

        device = db.query(IoTDevice).filter(
            IoTDevice.device_name == DEVICE_NAME
        ).first()

        if not device:
            device = IoTDevice(
                destination_id=destination.id,
                device_name=DEVICE_NAME,
                device_type="simulated_multisensor",
                location_description="Zona turística de Cusco (ubicación simulada)",
                is_active=True
            )

            db.add(device)
            db.flush()

            print("Dispositivo IoT registrado.")
        else:
            print("El dispositivo IoT ya existe.")

        inserted = 0

        for data in READINGS:
            existing = db.query(SensorReading).filter(
                SensorReading.device_id == device.id,
                SensorReading.reading_type == data["reading_type"],
                SensorReading.reading_value == data["reading_value"],
                SensorReading.unit == data["unit"]
            ).first()

            if existing:
                print(
                    f"Lectura ya existente: "
                    f"{data['reading_type']} - {data['reading_value']}"
                )
                continue

            reading = SensorReading(
                device_id=device.id,
                reading_type=data["reading_type"],
                reading_value=data["reading_value"],
                unit=data["unit"]
            )

            db.add(reading)
            inserted += 1

            print(
                f"Lectura agregada: {data['reading_type']} - "
                f"{data['reading_value']} {data['unit']}"
            )

        db.commit()

        print("\nCarga IoT finalizada correctamente.")
        print("Dispositivo:", DEVICE_NAME)
        print("Lecturas nuevas:", inserted)

    except Exception as e:
        db.rollback()
        print("Error al registrar datos IoT:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_iot()
