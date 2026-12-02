
import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
    Activity,
    ArrowLeft,
    Droplets,
    Thermometer,
    Wifi,
    WifiOff,
    RefreshCw,
    Cpu,
    Clock3,
} from "lucide-react";

import {
    obtenerDispositivosIoT,
    obtenerLecturasIoT,
} from "../services/api";

import "./IoTDashboard.css";

function IoTDashboard() {
    const [dispositivos, setDispositivos] = useState([]);
    const [lecturas, setLecturas] = useState([]);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState("");
    const [actualizando, setActualizando] = useState(false);

    const cargarDatos = useCallback(async () => {
        if (actualizando) return;

        try {
            setActualizando(true);
            setError("");

            const [devices, readings] = await Promise.all([
                obtenerDispositivosIoT(),
                obtenerLecturasIoT(1, 50),
            ]);

            setDispositivos(Array.isArray(devices) ? devices : []);
            setLecturas(Array.isArray(readings) ? readings : []);

        } catch (err) {
            console.error("Error al cargar monitoreo IoT:", err);
            setError(
                "No se pudo actualizar la información. Verifica que el backend esté activo."
            );
        } finally {
            setCargando(false);
            setActualizando(false);
        }
    }, [actualizando]);

    useEffect(() => {
        cargarDatos();

        const intervalo = setInterval(cargarDatos, 10000);
        return () => clearInterval(intervalo);
    }, [cargarDatos]);

    const temperatura = useMemo(
        () => lecturas.find((item) =>
            ["temperature", "temperatura"].includes(
                String(item.reading_type).toLowerCase()
            )
        ),
        [lecturas]
    );

    const humedad = useMemo(
        () => lecturas.find((item) =>
            ["humidity", "humedad"].includes(
                String(item.reading_type).toLowerCase()
            )
        ),
        [lecturas]
    );

    const dispositivo = dispositivos[0];
    const activo = Boolean(dispositivo?.is_active);

    const datosGrafico = useMemo(() => {
        return [...lecturas]
            .filter((item) =>
                ["temperature", "temperatura"].includes(
                    String(item.reading_type).toLowerCase()
                )
            )
            .reverse()
            .slice(-12);
    }, [lecturas]);

    const datosGraficoHumedad = useMemo(() => {
        return [...lecturas]
            .filter((item) =>
                ["humidity", "humedad"].includes(
                    String(item.reading_type).toLowerCase()
                )
            )
            .reverse()
            .slice(-12);
    }, [lecturas]);

    const obtenerFecha = (registro) => {
        const valor =
            registro.created_at ??
            registro.timestamp ??
            registro.recorded_at ??
            registro.fecha_registro ??
            registro.fecha;

        if (!valor) return "Fecha no disponible";

        const fecha = new Date(valor);

        if (Number.isNaN(fecha.getTime())) {
            return "Fecha no disponible";
        }

        return fecha.toLocaleString("es-PE", {
            dateStyle: "short",
            timeStyle: "short",
        });
    };

    const obtenerCoordenadasGrafico = (datos) => {
        const registros = datos.filter(
            (item) => Number.isFinite(Number(item.reading_value))
        );

        if (registros.length === 0) return [];

        const valores = registros.map(
            (item) => Number(item.reading_value)
        );

        const minimo = Math.min(...valores);
        const maximo = Math.max(...valores);
        const rango = maximo - minimo || 1;

        return registros.map((item, indice) => {
            const x = registros.length <= 1
                ? 50
                : 4 + (indice / (registros.length - 1)) * 92;

            const valor = Number(item.reading_value);
            const y = 22 - ((valor - minimo) / rango) * 16;

            return {
                x,
                y,
                registro: item,
            };
        });
    };

    return (
        <div className="iot-page">
            <header className="iot-header">
                <Link to="/" className="iot-back-link">
                    <ArrowLeft size={18} />
                    Volver a TravelSmart AI
                </Link>

                <div className="iot-header-brand">
                    <div className="iot-brand-icon">
                        <Activity size={23} />
                    </div>
                    <div>
                        <strong>TravelSmart AI</strong>
                        <span>Centro de monitoreo IoT</span>
                    </div>
                </div>

            </header>

            <main className="iot-container">
                <section className="iot-welcome">
                    <div>
                        <span className="iot-eyebrow">INTERNET DE LAS COSAS · IoT</span>
                        <h1>Monitoreo inteligente</h1>
                        <p>
                            Supervisión de las condiciones ambientales del destino turístico
                            mediante sensores conectados.
                        </p>
                    </div>

                    <div className={`iot-connection ${activo ? "online" : "offline"}`}>
                        {activo ? <Wifi size={19} /> : <WifiOff size={19} />}
                        <span>{activo ? "Dispositivo activo" : "Dispositivo inactivo"}</span>
                    </div>
                </section>

                {error && <div className="iot-error">{error}</div>}

                {cargando ? (
                    <div className="iot-loading">Cargando información del dispositivo...</div>
                ) : (
                    <>
                        <section className="iot-device-card">
                            <div className="iot-device-icon">
                                <Cpu size={25} />
                            </div>
                            <div className="iot-device-info">
                                <span>DISPOSITIVO CONECTADO</span>
                                <h2>{dispositivo?.device_name || "Dispositivo IoT"}</h2>
                                <p>
                                    {dispositivo?.location_description || "Ubicación no especificada"}
                                </p>
                            </div>
                            <div className="iot-device-id">
                                <span>ID del dispositivo</span>
                                <strong>#{dispositivo?.id ?? 1}</strong>
                            </div>
                        </section>

                        <section className="iot-metrics">
                            <article className="iot-metric-card temperature">
                                <div className="iot-metric-top">
                                    <div className="iot-metric-icon">
                                        <Thermometer size={23} />
                                    </div>
                                    <span>Temperatura</span>
                                </div>
                                <strong>
                                    {temperatura?.reading_value ?? "--"}
                                    <small> {temperatura?.unit || "°C"}</small>
                                </strong>
                                <p>Última lectura: {obtenerFecha(temperatura)}</p>
                            </article>

                            <article className="iot-metric-card humidity">
                                <div className="iot-metric-top">
                                    <div className="iot-metric-icon">
                                        <Droplets size={23} />
                                    </div>
                                    <span>Humedad</span>
                                </div>
                                <strong>
                                    {humedad?.reading_value ?? "--"}
                                    <small> {humedad?.unit || "%"}</small>
                                </strong>
                                <p>Última lectura: {obtenerFecha(humedad)}</p>
                            </article>

                            <article className="iot-metric-card readings">
                                <div className="iot-metric-top">
                                    <div className="iot-metric-icon">
                                        <Activity size={23} />
                                    </div>
                                    <span>Registros recibidos</span>
                                </div>
                                <strong>{lecturas.length}</strong>
                                <p>Lecturas almacenadas en el sistema</p>
                            </article>
                        </section>



                        <section className="iot-panel">
                            <div className="iot-panel-heading">
                                <div>
                                    <span className="iot-eyebrow">SENSOR DHT22</span>
                                    <h2>Historial de temperatura</h2>
                                </div>
                                <span className="iot-reading-count">
                                    {datosGrafico.length} lecturas
                                </span>
                            </div>

                            <div className="iot-chart">
                                <div className="iot-chart-value">
                                    {temperatura?.reading_value ?? "--"} °C
                                </div>

                                {datosGrafico.length > 0 ? (
                                    <svg
                                        viewBox="0 0 100 27"
                                        preserveAspectRatio="xMidYMid meet"
                                    >
                                        <line x1="0" y1="6" x2="100" y2="6" />
                                        <line x1="0" y1="14" x2="100" y2="14" />
                                        <line x1="0" y1="22" x2="100" y2="22" />

                                        {datosGrafico.length > 1 && (
                                            <polyline
                                                points={obtenerCoordenadasGrafico(datosGrafico)
                                                    .map((punto) => `${punto.x},${punto.y}`)
                                                    .join(" ")}
                                                className="iot-chart-line"
                                            />
                                        )}

                                        {obtenerCoordenadasGrafico(datosGrafico).map((punto) => (
                                            <circle
                                                key={punto.registro.id}
                                                cx={punto.x}
                                                cy={punto.y}
                                                r="1.8"
                                                className="iot-chart-point"
                                            >
                                                <title>
                                                    Temperatura: {punto.registro.reading_value} °C{"\n"}
                                                    Fecha: {obtenerFecha(punto.registro)}
                                                </title>
                                            </circle>
                                        ))}
                                    </svg>
                                ) : (
                                    <p className="iot-empty">Sin lecturas de temperatura.</p>
                                )}

                                <div className="iot-chart-labels">
                                    <span>Lecturas anteriores</span>
                                    <span>Lectura reciente</span>
                                </div>
                            </div>
                        </section>



                        <section className="iot-panel">
                            <div className="iot-panel-heading">
                                <div>
                                    <span className="iot-eyebrow">SENSOR DHT22</span>
                                    <h2>Historial de humedad</h2>
                                </div>
                                <span className="iot-reading-count">
                                    {datosGraficoHumedad.length} lecturas
                                </span>
                            </div>

                            <div className="iot-chart">
                                <div className="iot-chart-value">
                                    {humedad?.reading_value ?? "--"} %
                                </div>

                                {datosGraficoHumedad.length > 0 ? (
                                    <svg
                                        viewBox="0 0 100 27"
                                        preserveAspectRatio="xMidYMid meet"
                                    >
                                        <line x1="0" y1="6" x2="100" y2="6" />
                                        <line x1="0" y1="14" x2="100" y2="14" />
                                        <line x1="0" y1="22" x2="100" y2="22" />

                                        {datosGraficoHumedad.length > 1 && (
                                            <polyline
                                                points={obtenerCoordenadasGrafico(datosGraficoHumedad)
                                                    .map((punto) => `${punto.x},${punto.y}`)
                                                    .join(" ")}
                                                className="iot-chart-line"
                                            />
                                        )}

                                        {obtenerCoordenadasGrafico(datosGraficoHumedad).map((punto) => (
                                            <circle
                                                key={punto.registro.id}
                                                cx={punto.x}
                                                cy={punto.y}
                                                r="1.8"
                                                className="iot-chart-point"
                                            >
                                                <title>
                                                    Humedad: {punto.registro.reading_value} %{"\n"}
                                                    Fecha: {obtenerFecha(punto.registro)}
                                                </title>
                                            </circle>
                                        ))}
                                    </svg>
                                ) : (
                                    <p className="iot-empty">Sin lecturas de humedad.</p>
                                )}

                                <div className="iot-chart-labels">
                                    <span>Lecturas anteriores</span>
                                    <span>Lectura reciente</span>
                                </div>
                            </div>
                        </section>



                        <section className="iot-panel">
                            <div className="iot-panel-heading">
                                <div>
                                    <span className="iot-eyebrow">DATOS DEL DISPOSITIVO</span>
                                    <h2>Últimas lecturas recibidas</h2>
                                </div>
                                <span className="iot-reading-count">
                                    {lecturas.length} registros
                                </span>
                            </div>

                            <div className="iot-table-wrapper">
                                <table className="iot-table">
                                    <thead>
                                        <tr>
                                            <th>Tipo de lectura</th>
                                            <th>Valor</th>
                                            <th>Unidad</th>
                                            <th>Fecha y hora</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {lecturas.map((item) => (
                                            <tr key={item.id}>
                                                <td>{item.reading_type}</td>
                                                <td><strong>{item.reading_value}</strong></td>
                                                <td>{item.unit || "--"}</td>
                                                <td>{obtenerFecha(item)}</td>
                                            </tr>
                                        ))}
                                        {lecturas.length === 0 && (
                                            <tr>
                                                <td colSpan="4">No hay lecturas registradas.</td>
                                            </tr>
                                        )}
                                    </tbody>
                                </table>
                            </div>
                        </section>

                        <div className="iot-update-note">
                            <Clock3 size={16} />
                            El panel consulta nuevos datos automáticamente cada 10 segundos.
                        </div>
                    </>
                )}
            </main>
        </div>
    );
}

export default IoTDashboard;
