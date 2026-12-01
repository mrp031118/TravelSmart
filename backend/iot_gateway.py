
import json
import os
import secrets
import urllib.error
import urllib.request

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse

from app.schemas.iot import SensorReadingCreate

app = FastAPI(
    title="TravelSmart AI - IoT Gateway",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

API_TOKEN = os.getenv("TRAVELSMART_IOT_TOKEN")

BACKEND_URL = "http://127.0.0.1:8000/api/iot/readings"


@app.post("/ingest")
def receive_sensor_reading(
    reading: SensorReadingCreate,
    x_api_token: str | None = Header(default=None, alias="X-API-Token")
):
    if not API_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="Gateway sin configurar"
        )

    if not x_api_token or not secrets.compare_digest(
        x_api_token, API_TOKEN
    ):
        raise HTTPException(
            status_code=401,
            detail="Token no válido"
        )

    payload = reading.model_dump()

    request = urllib.request.Request(
        BACKEND_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))

            return JSONResponse(
                content=result,
                status_code=response.status
            )

    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")

        raise HTTPException(
            status_code=error.code,
            detail=detail
        )

    except urllib.error.URLError:
        raise HTTPException(
            status_code=502,
            detail="No se pudo conectar con el backend principal"
        )
