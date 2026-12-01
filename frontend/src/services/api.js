
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
  headers: {
    "Content-Type": "application/json",
  },
});

export const obtenerDestinos = async () => {
  const respuesta = await api.get("/destinations/");
  return respuesta.data;
};

export const obtenerPaquetes = async () => {
  const respuesta = await api.get("/packages/");
  return respuesta.data;
};

export const obtenerActividades = async () => {
  const respuesta = await api.get("/activities/");
  return respuesta.data;
};


export const obtenerDetallePaquete = async (packageId) => {
  const respuesta = await api.get(`/packages/${packageId}`);
  return respuesta.data;
};

// =====================================
// REGISTRO DE CLIENTES
// =====================================

export const crearCliente = async (datos) => {
  const respuesta = await api.post("/customers/", datos);
  return respuesta.data;
};

// =====================================
// REGISTRO DE SOLICITUDES DE VIAJE
// =====================================

export const crearSolicitudViaje = async (datos) => {
  const respuesta = await api.post("/travel-requests/", datos);
  return respuesta.data;
};

// =====================================
// GENERACIÓN DE COTIZACIONES
// =====================================

export const crearCotizacion = async (datos) => {
  const respuesta = await api.post("/quotes/", datos);
  return respuesta.data;
};

export const obtenerRecomendaciones = async (datos) => {
  const respuesta = await api.post("/ai/recommendations", datos);
  return respuesta.data;
};

// =====================================
// MONITOREO IoT
// =====================================

export const obtenerDispositivosIoT = async () => {
  const respuesta = await api.get("/iot/devices");
  return respuesta.data;
};

export const obtenerLecturasIoT = async (
  deviceId = null,
  limit = 50
) => {
  const respuesta = await api.get("/iot/readings", {
    params: {
      ...(deviceId ? { device_id: deviceId } : {}),
      limit,
    },
  });

  return respuesta.data;
};


// =====================================
// GESTIÓN DE COTIZACIONES
// =====================================

export const obtenerCotizaciones = async () => {
  const respuesta = await api.get("/quotes/");
  return respuesta.data;
};

export const aceptarCotizacion = async (quoteId) => {
  const respuesta = await api.patch(`/quotes/${quoteId}/status`, {
    status: "accepted",
  });
  return respuesta.data;
};


export default api;

