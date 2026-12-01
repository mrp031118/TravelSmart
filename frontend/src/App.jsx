
import { useEffect, useState } from "react";
import {
  MapPin,
  Search,
  Sparkles,
  CalendarDays,
  Users,
  ArrowRight,
  Compass,
  Menu,
  X,
} from "lucide-react";

import {
  obtenerDestinos,
  obtenerPaquetes,
  obtenerDetallePaquete,
  crearCliente,
  crearSolicitudViaje,
  crearCotizacion,
  obtenerRecomendaciones,
  obtenerCotizaciones,
  aceptarCotizacion as aceptarCotizacionApi,
} from "./services/api";

import "./App.css";
import { useLocation } from "react-router-dom";
import IoTDashboard from "./components/IoTDashboard";

function App() {
  const location = useLocation();

  if (location.pathname === "/monitoreo-iot") {
    return <IoTDashboard />;
  }
  const [destinos, setDestinos] = useState([]);
  const [paquetes, setPaquetes] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [menuAbierto, setMenuAbierto] = useState(false);
  const [destinoSeleccionado, setDestinoSeleccionado] = useState("");
  const [fechaViaje, setFechaViaje] = useState("");
  const [fechaViajeIA, setFechaViajeIA] = useState("");
  const [cantidadViajeros, setCantidadViajeros] = useState(1);
  const [busquedaRealizada, setBusquedaRealizada] = useState(false);
  const [paqueteSeleccionado, setPaqueteSeleccionado] = useState(null);
  const [detallePaquete, setDetallePaquete] = useState(null);
  const [cargandoDetalle, setCargandoDetalle] = useState(false);
  const [errorDetalle, setErrorDetalle] = useState("");
  const [actividadesSeleccionadas, setActividadesSeleccionadas] = useState([]);
  const [modalAbierto, setModalAbierto] = useState(false);
  const [mostrarFormulario, setMostrarFormulario] = useState(false);
  const [procesandoCotizacion, setProcesandoCotizacion] = useState(false);
  const [errorCotizacion, setErrorCotizacion] = useState("");
  const [cotizacionGenerada, setCotizacionGenerada] = useState(null);
  const [clienteCotizacion, setClienteCotizacion] = useState(null);
  const [solicitudCotizacion, setSolicitudCotizacion] = useState(null);
  const [cotizaciones, setCotizaciones] = useState([]);
  const [cargandoCotizaciones, setCargandoCotizaciones] = useState(false);
  const [aceptandoId, setAceptandoId] = useState(null);
  const [errorListaCotizaciones, setErrorListaCotizaciones] = useState("");
  const [mensajeCotizaciones, setMensajeCotizaciones] = useState("");


  const [datosCliente, setDatosCliente] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone: "",
    document_type: "DNI",
    document_number: "",
  });

  const [fechaRetorno, setFechaRetorno] = useState("");

  // Estados del asistente de recomendaciones
  const [destinoIA, setDestinoIA] = useState("");
  const [presupuestoIA, setPresupuestoIA] = useState("");
  const [viajerosIA, setViajerosIA] = useState(1);
  const [preferenciasIA, setPreferenciasIA] = useState("");

  const [cargandoRecomendaciones, setCargandoRecomendaciones] = useState(false);
  const [errorRecomendaciones, setErrorRecomendaciones] = useState("");
  const [recomendaciones, setRecomendaciones] = useState(null);
  const [modalRecomendacionesAbierto, setModalRecomendacionesAbierto] = useState(false);

  const paquetesFiltrados = destinoSeleccionado
    ? paquetes.filter(
      (paquete) =>
        paquete.destination_name?.toLowerCase() ===
        destinoSeleccionado.toLowerCase()
    )
    : paquetes;

  const buscarPaquetes = (e) => {
    e.preventDefault();
    setBusquedaRealizada(true);

    document.getElementById("paquetes")?.scrollIntoView({
      behavior: "smooth",
    });
  };

  const seleccionarPaquete = async (paquete) => {
    try {
      setCargandoDetalle(true);
      setErrorDetalle("");
      setPaqueteSeleccionado(paquete);
      setActividadesSeleccionadas([]);


      const detalle = await obtenerDetallePaquete(paquete.id);

      setDetallePaquete(detalle);
      setModalAbierto(true);

      console.log("Detalle del paquete:", detalle);
    } catch (error) {
      console.error("Error al consultar paquete:", error);
      setErrorDetalle("No se pudo cargar el detalle del paquete.");
      setDetallePaquete(null);
    } finally {
      setCargandoDetalle(false);
    }
  };


  const generarCotizacion = async (e) => {
    e.preventDefault();

    if (procesandoCotizacion) return;

    setErrorCotizacion("");
    setProcesandoCotizacion(true);

    try {
      // 1. Registrar al cliente
      const cliente = await crearCliente(datosCliente);
      setClienteCotizacion(cliente);

      console.log("Cliente registrado:", cliente);

      // 2. Crear la solicitud de viaje
      const solicitud = await crearSolicitudViaje({
        customer_id: cliente.id,
        destination_id: detallePaquete.destination_id,
        travel_date: fechaViaje,
        return_date: fechaRetorno,
        travelers: cantidadViajeros,
        budget: null,
        currency: detallePaquete.currency,
        preferences: null,
      });
      setSolicitudCotizacion(solicitud);

      console.log("Solicitud creada:", solicitud);

      // 3. Generar la cotización
      const cotizacion = await crearCotizacion({
        travel_request_id: solicitud.id,
        package_id: detallePaquete.id,
        additional_activities: actividadesSeleccionadas.map(
          (activityId) => ({
            activity_id: activityId,
          })
        ),
      });

      console.log("Cotización generada:", cotizacion);

      // Guardar el resultado
      setCotizacionGenerada(cotizacion);

      setMostrarFormulario(false);
      setModalAbierto(false);

    } catch (error) {
      console.error("Error al generar cotización:", error);

      const mensaje =
        error.response?.data?.detail ||
        "No se pudo generar la cotización. Verifica los datos ingresados.";

      setErrorCotizacion(
        typeof mensaje === "string"
          ? mensaje
          : JSON.stringify(mensaje)
      );

    } finally {
      setProcesandoCotizacion(false);
    }
  };


  const buscarRecomendacionesIA = async (e) => {
    e.preventDefault();

    setCargandoRecomendaciones(true);
    setErrorRecomendaciones("");
    setRecomendaciones(null);

    try {
      const datos = {
        destination: destinoIA.trim() || null,
        budget: presupuestoIA === "" ? null : Number(presupuestoIA),
        travelers: Number(viajerosIA),
        preferences: preferenciasIA.trim() || null,
      };

      const resultado = await obtenerRecomendaciones(datos);

      setRecomendaciones(resultado);
      setModalRecomendacionesAbierto(true);

    } catch (error) {
      console.error("Error al obtener recomendaciones:", error);

      setErrorRecomendaciones(
        error.response?.data?.detail ||
        "No se pudieron obtener las recomendaciones. Inténtalo nuevamente."
      );

    } finally {
      setCargandoRecomendaciones(false);
    }
  };

  const seleccionarPaqueteRecomendado = (recomendacion) => {
    const paquete = paquetes.find(
      (item) => item.id === recomendacion.package_id
    );

    if (paquete) {
      // Cerrar el modal de recomendaciones
      setModalRecomendacionesAbierto(false);

      // Conservar la cantidad de viajeros
      setCantidadViajeros(Number(viajerosIA));

      // Conservar la fecha elegida en el asistente IA
      setFechaViaje(fechaViajeIA);

      // Abrir el detalle del paquete
      seleccionarPaquete(paquete);
    }
  };

  const imprimirCotizacion = () => {
    window.print();
  };

  const cargarCotizaciones = async () => {
    try {
      setCargandoCotizaciones(true);
      setErrorListaCotizaciones("");

      const datos = await obtenerCotizaciones();
      setCotizaciones(datos);
    } catch (error) {
      console.error("Error al cargar cotizaciones:", error);
      setErrorListaCotizaciones("No se pudieron cargar las cotizaciones.");
    } finally {
      setCargandoCotizaciones(false);
    }
  };

  const manejarAceptacionCotizacion = async (quoteId) => {
    const confirmar = window.confirm(
      "¿Estás seguro de aceptar esta cotización?"
    );

    if (!confirmar) return;

    try {
      setAceptandoId(quoteId);
      setMensajeCotizaciones("");
      setErrorListaCotizaciones("");

      await aceptarCotizacionApi(quoteId);

      setMensajeCotizaciones(
        `¡Cotización aceptada! Se notificó el evento a n8n.`
      );

      await cargarCotizaciones();
    } catch (error) {
      console.error("Error al aceptar cotización:", error);

      setErrorListaCotizaciones(
        error.response?.data?.detail ||
        "No se pudo aceptar la cotización."
      );
    } finally {
      setAceptandoId(null);
    }
  };

  useEffect(() => {
    cargarCotizaciones();
  }, []);

  useEffect(() => {
    const cargarDatos = async () => {
      try {
        const [datosDestinos, datosPaquetes] = await Promise.all([
          obtenerDestinos(),
          obtenerPaquetes(),
        ]);

        setDestinos(datosDestinos);
        setPaquetes(datosPaquetes);
      } catch (error) {
        console.error("Error al cargar información:", error);
        setError("No pudimos cargar los destinos. Verifica que el backend esté funcionando.");
      } finally {
        setCargando(false);
      }
    };

    cargarDatos();
  }, []);

  return (
    <div className="app">
      <header className="navbar">
        <a href="#" className="brand">
          <span className="brand-icon">
            <Compass size={24} />
          </span>
          <span>TravelSmart <strong>AI</strong></span>
        </a>

        <button
          className="menu-toggle"
          onClick={() => setMenuAbierto(!menuAbierto)}
          aria-label="Abrir menú"
        >
          {menuAbierto ? <X /> : <Menu />}
        </button>

        <nav className={menuAbierto ? "nav-links open" : "nav-links"}>
          <a href="#inicio" onClick={() => setMenuAbierto(false)}>Inicio</a>
          <a href="#destinos" onClick={() => setMenuAbierto(false)}>Destinos</a>
          <a href="#paquetes" onClick={() => setMenuAbierto(false)}>Paquetes</a>
          <a href="#asistente" onClick={() => setMenuAbierto(false)}>Asistente IA</a>
          <a href="/monitoreo-iot">Monitoreo IoT</a>
          <a
            href="#mis-cotizaciones"
            onClick={() => setMenuAbierto(false)}
          >
            Mis cotizaciones
          </a>
        </nav>

        <a href="#asistente" className="nav-button">
          Planificar viaje <ArrowRight size={17} />
        </a>
      </header>

      <main>
        <section className="hero" id="inicio">
          <div className="hero-content">
            <span className="eyebrow">
              <Sparkles size={15} /> TU PRÓXIMA AVENTURA COMIENZA AQUÍ
            </span>

            <h1>
              Descubre el Perú.
              <br />
              <span>Viaja inteligentemente.</span>
            </h1>

            <p>
              Explora destinos increíbles y encuentra experiencias únicas.
              Nuestra inteligencia artificial te ayuda a planificar el viaje ideal.
            </p>

            <div className="hero-actions">
              <a href="#destinos" className="primary-button">
                Explorar destinos <ArrowRight size={18} />
              </a>
              <a href="#asistente" className="secondary-button">
                <Sparkles size={17} /> Conocer asistente IA
              </a>
            </div>

            <div className="hero-stats">
              <div><strong>5</strong><span>Destinos</span></div>
              <div><strong>8</strong><span>Paquetes</span></div>
              <div><strong>15</strong><span>Experiencias</span></div>
            </div>
          </div>

          <div className="hero-decoration">
            <div className="floating-card">
              <MapPin size={19} />
              <div>
                <strong>Explora el Perú</strong>
                <span>Experiencias por descubrir</span>
              </div>
            </div>
          </div>
        </section>


        <section className="search-section">
          <div className="search-heading">
            <span>COMIENZA A PLANIFICAR</span>
            <h2>¿A dónde quieres viajar?</h2>
          </div>

          <form className="search-bar" onSubmit={buscarPaquetes}>
            <div className="search-field">
              <MapPin />
              <div>
                <label htmlFor="destino">Destino</label>
                <select
                  id="destino"
                  value={destinoSeleccionado}
                  onChange={(e) => setDestinoSeleccionado(e.target.value)}
                >
                  <option value="">Todos los destinos</option>
                  {destinos.map((destino) => (
                    <option key={destino.id} value={destino.name}>
                      {destino.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="search-field">
              <CalendarDays />
              <div>
                <label htmlFor="fecha">Fecha de viaje</label>
                <input
                  id="fecha"
                  type="date"
                  min={new Date().toLocaleDateString("en-CA")}
                  value={fechaViaje}
                  onChange={(e) => setFechaViaje(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="search-field">
              <Users />
              <div>
                <label htmlFor="viajeros">Viajeros</label>
                <input
                  id="viajeros"
                  type="number"
                  min="1"
                  value={cantidadViajeros}
                  onChange={(e) =>
                    setCantidadViajeros(Number(e.target.value))
                  }
                  required
                />
              </div>
            </div>

            <button type="submit" className="search-button">
              <Search size={19} /> Explorar
            </button>
          </form>
        </section>


        <section className="section destinations-section" id="destinos">
          <div className="section-heading">
            <div>
              <span className="section-label">DESTINOS DESTACADOS</span>
              <h2>Lugares que te enamorarán</h2>
              <p>Descubre la diversidad y belleza de los destinos peruanos.</p>
            </div>
            <span className="section-count">
              {destinos.length} destinos disponibles
            </span>
          </div>

          {error && <p className="error-message">{error}</p>}

          {cargando ? (
            <p className="loading-message">Descubriendo destinos...</p>
          ) : (
            <div className="destination-grid">
              {destinos.map((destino) => (
                <article className="destination-card" key={destino.id}>
                  <div className="destination-image">
                    <img
                      src={`https://images.unsplash.com/photo-1519681393784-d120267933ba?w=700&q=80`}
                      alt={destino.name}
                    />
                    <span className="destination-region">{destino.region}</span>
                  </div>

                  <div className="destination-info">
                    <h3>{destino.name}</h3>
                    <p>{destino.description}</p>
                    <div className="destination-footer">
                      <span><MapPin size={15} /> {destino.country}</span>
                      <ArrowRight size={18} />
                    </div>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="section packages-section" id="paquetes">
          <div className="section-heading">
            <div>
              <span className="section-label">EXPERIENCIAS SELECCIONADAS</span>
              <h2>Paquetes para cada aventura</h2>
              <p>Encuentra experiencias preparadas para tu próximo viaje.</p>
            </div>
          </div>


          {cargando ? (
            <p className="loading-message">Cargando paquetes...</p>
          ) : (
            <>
              {busquedaRealizada && (
                <p className="search-results">
                  {paquetesFiltrados.length > 0
                    ? `Encontramos ${paquetesFiltrados.length} paquetes disponibles.`
                    : "No encontramos paquetes para este destino."}
                </p>
              )}

              <div className="package-grid">
                {paquetesFiltrados.map((paquete) => (
                  <article className="package-card" key={paquete.id}>
                    <div className="package-icon">
                      <Compass size={24} />
                    </div>
                    <span>{paquete.destination_name}</span>
                    <h3>{paquete.name}</h3>
                    <p>{paquete.description}</p>

                    <div className="package-bottom">
                      <div>
                        <small>Desde</small>
                        <strong>
                          S/ {Number(paquete.base_price_per_person).toFixed(2)}
                        </strong>
                        <small>por persona</small>
                      </div>
                      <span className="package-duration">
                        {paquete.duration_days} días
                      </span>
                    </div>
                    <button
                      className="select-package-button"
                      type="button"
                      onClick={() => seleccionarPaquete(paquete)}
                    >
                      Seleccionar paquete <ArrowRight size={17} />
                    </button>
                  </article>
                ))}
              </div>
            </>
          )}
        </section>



        {modalAbierto && detallePaquete && (
          <div
            className="modal-overlay"
            onClick={() => setModalAbierto(false)}
          >
            <div
              className="package-modal"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header">
                <div>
                  <span className="section-label">
                    PAQUETE SELECCIONADO
                  </span>
                  <h2>{detallePaquete.name}</h2>
                  <p>
                    {detallePaquete.duration_days} días ·{" "}
                    {detallePaquete.destination_name}
                  </p>
                </div>

                <button
                  className="modal-close"
                  type="button"
                  onClick={() => setModalAbierto(false)}
                  aria-label="Cerrar ventana"
                >
                  <X size={22} />
                </button>
              </div>

              <div className="modal-body">
                <p>{detallePaquete.description}</p>

                <div className="modal-package-price">
                  <span>Precio base por persona</span>
                  <strong>
                    S/ {Number(
                      detallePaquete.base_price_per_person
                    ).toFixed(2)}
                  </strong>
                </div>

                <h3>Elige tus experiencias</h3>

                <div className="modal-activities">
                  {detallePaquete.activities.map((actividad) => (
                    <label
                      className="activity-option"
                      key={actividad.activity_id}
                    >
                      <input
                        type="checkbox"
                        disabled={actividad.is_included}
                        checked={
                          actividad.is_included ||
                          actividadesSeleccionadas.includes(
                            actividad.activity_id
                          )
                        }
                        onChange={(e) => {
                          setActividadesSeleccionadas((actuales) =>
                            e.target.checked
                              ? [...actuales, actividad.activity_id]
                              : actuales.filter(
                                (id) => id !== actividad.activity_id
                              )
                          );
                        }}
                      />

                      <span className="activity-information">
                        <strong>{actividad.name}</strong>
                        <small>
                          {actividad.is_included
                            ? "Incluida en el paquete"
                            : `Adicional: S/ ${Number(
                              actividad.price_per_person
                            ).toFixed(2)} por persona`}
                        </small>
                      </span>

                      {actividad.is_included && (
                        <span className="included-label">
                          Incluida
                        </span>
                      )}
                    </label>
                  ))}
                </div>

                <div className="modal-total">
                  <span>Precio por persona con adicionales</span>
                  <strong>
                    S/ {(
                      Number(detallePaquete.base_price_per_person) +
                      detallePaquete.activities
                        .filter((actividad) =>
                          actividadesSeleccionadas.includes(
                            actividad.activity_id
                          )
                        )
                        .reduce(
                          (total, actividad) =>
                            total + Number(actividad.price_per_person),
                          0
                        )
                    ).toFixed(2)}
                  </strong>
                </div>

                <button
                  type="button"
                  className="modal-confirm-button"
                  onClick={() => {
                    setModalAbierto(false);
                    setMostrarFormulario(true);
                  }}
                >
                  Confirmar selección <ArrowRight size={18} />
                </button>
              </div>
            </div>
          </div>
        )}

        {mostrarFormulario && detallePaquete && (
          <div className="modal-overlay">
            <div className="package-modal">
              <div className="modal-header">
                <div>
                  <span className="section-label">DATOS DEL VIAJERO</span>
                  <h2>Completa tu información</h2>
                  <p>{detallePaquete.name}</p>
                </div>

                <button
                  className="modal-close"
                  type="button"
                  onClick={() => setMostrarFormulario(false)}
                >
                  <X size={22} />
                </button>
              </div>

              <form
                className="modal-body traveler-form"
                onSubmit={generarCotizacion}
              >
                <h3>Información personal</h3>

                <div className="form-grid">

                  {/* NOMBRES */}
                  <div className="form-field">
                    <label htmlFor="first_name">Nombres</label>
                    <input
                      id="first_name"
                      type="text"
                      placeholder="Ingresa tus nombres"
                      required
                      value={datosCliente.first_name}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          first_name: e.target.value,
                        })
                      }
                    />
                  </div>

                  {/* APELLIDOS */}
                  <div className="form-field">
                    <label htmlFor="last_name">Apellidos</label>
                    <input
                      id="last_name"
                      type="text"
                      placeholder="Ingresa tus apellidos"
                      required
                      value={datosCliente.last_name}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          last_name: e.target.value,
                        })
                      }
                    />
                  </div>

                  {/* CORREO */}
                  <div className="form-field full-width">
                    <label htmlFor="email">Correo electrónico</label>
                    <input
                      id="email"
                      type="email"
                      placeholder="ejemplo@correo.com"
                      required
                      value={datosCliente.email}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          email: e.target.value,
                        })
                      }
                    />
                  </div>

                  {/* TELÉFONO */}
                  <div className="form-field">
                    <label htmlFor="phone">Teléfono</label>
                    <input
                      id="phone"
                      type="tel"
                      placeholder="Ej. 987654321"
                      value={datosCliente.phone}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          phone: e.target.value,
                        })
                      }
                    />
                  </div>

                  {/* TIPO DE DOCUMENTO */}
                  <div className="form-field">
                    <label htmlFor="document_type">Tipo de documento</label>
                    <select
                      id="document_type"
                      value={datosCliente.document_type}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          document_type: e.target.value,
                        })
                      }
                    >
                      <option value="DNI">DNI</option>
                      <option value="CE">Carné de extranjería</option>
                      <option value="Pasaporte">Pasaporte</option>
                    </select>
                  </div>

                  {/* NÚMERO DE DOCUMENTO */}
                  <div className="form-field full-width">
                    <label htmlFor="document_number">Número de documento</label>
                    <input
                      id="document_number"
                      type="text"
                      placeholder="Ingresa tu número de documento"
                      value={datosCliente.document_number}
                      onChange={(e) =>
                        setDatosCliente({
                          ...datosCliente,
                          document_number: e.target.value,
                        })
                      }
                    />
                  </div>

                </div>

                <h3>Datos del viaje</h3>

                <div className="form-grid">

                  {/* FECHA DE RETORNO */}
                  <div className="form-field full-width">
                    <label htmlFor="fechaRetorno">Fecha de retorno</label>
                    <input
                      id="fechaRetorno"
                      type="date"
                      required
                      min={
                        fechaViaje
                          ? (() => {
                            const fecha = new Date(`${fechaViaje}T00:00:00`);
                            fecha.setDate(fecha.getDate() + 1);
                            return fecha.toLocaleDateString("en-CA");
                          })()
                          : new Date().toLocaleDateString("en-CA")
                      }
                      value={fechaRetorno}
                      onChange={(e) => setFechaRetorno(e.target.value)}
                    />
                  </div>

                  {/* FECHA DE SALIDA */}
                  <div className="modal-package-price">
                    <span>Fecha de salida</span>
                    <strong>{fechaViaje || "No seleccionada"}</strong>
                  </div>

                  {/* CANTIDAD DE VIAJEROS */}
                  <div className="modal-package-price">
                    <span>Cantidad de viajeros</span>
                    <strong>{cantidadViajeros}</strong>
                  </div>

                </div>

                {errorCotizacion && (
                  <div className="error-message">
                    {errorCotizacion}
                  </div>
                )}

                <button
                  type="submit"
                  className="modal-confirm-button"
                  disabled={procesandoCotizacion}
                >
                  {procesandoCotizacion
                    ? "Generando cotización..."
                    : "Continuar con la cotización"}
                  <ArrowRight size={18} />
                </button>
              </form>
            </div>
          </div>
        )}




        {cotizacionGenerada && (
          <div className="modal-overlay">
            <div
              className="package-modal quote-modal"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header">
                <div>
                  <span className="section-label">
                    <Sparkles size={14} /> TRAVELSMART AI
                  </span>

                  <h2>
                    {cotizacionGenerada.status === "pending_custom_quote"
                      ? "¡Solicitud recibida!"
                      : "¡Tu cotización está lista!"}
                  </h2>

                  <p>
                    {cotizacionGenerada.status === "pending_custom_quote"
                      ? "Cotización personalizada pendiente de evaluación"
                      : `Número: ${cotizacionGenerada.quote_number}`}
                  </p>
                </div>

                <button
                  className="modal-close"
                  type="button"
                  onClick={() => setCotizacionGenerada(null)}
                  aria-label="Cerrar resultado"
                >
                  <X size={22} />
                </button>
              </div>

              <div className="quote-result-content">

                {/* RESULTADO: COTIZACIÓN PERSONALIZADA */}
                {cotizacionGenerada.status === "pending_custom_quote" ? (
                  <div className="quote-document-section">
                    <h4>Evaluación de tu solicitud</h4>

                    <p>
                      Tu viaje requiere una cotización personalizada porque
                      supera la duración del paquete seleccionado.
                    </p>

                    <div className="quote-summary-row">
                      <span>Duración incluida en el paquete</span>
                      <strong>
                        {cotizacionGenerada.package_duration_days} días
                      </strong>
                    </div>

                    <div className="quote-summary-row">
                      <span>Duración solicitada</span>
                      <strong>
                        {cotizacionGenerada.requested_duration_days} días
                      </strong>
                    </div>

                    <div className="quote-summary-row">
                      <span>Días adicionales por evaluar</span>
                      <strong>
                        {cotizacionGenerada.additional_days} días
                      </strong>
                    </div>

                    <p>
                      Un agente turístico deberá evaluar los servicios
                      correspondientes a los días adicionales antes de
                      establecer el precio final.
                    </p>

                    <p className="quote-disclaimer">
                      Esta solicitud aún no constituye una reserva ni
                      representa un pago confirmado.
                    </p>
                  </div>
                ) : (

                  /* RESULTADO: COTIZACIÓN NORMAL */
                  <>
                    <div className="quote-document-header">
                      <div>
                        <span className="section-label">
                          DOCUMENTO DE COTIZACIÓN
                        </span>
                        <h3>TravelSmart AI</h3>
                        <p>Tu próxima aventura comienza aquí.</p>
                      </div>

                      <div className="quote-document-number">
                        <strong>{cotizacionGenerada.quote_number}</strong>
                        <span>
                          {cotizacionGenerada.status === "draft"
                            ? "BORRADOR"
                            : cotizacionGenerada.status?.toUpperCase()}
                        </span>
                      </div>
                    </div>

                    <div className="quote-document-section">
                      <h4>Datos del cliente</h4>

                      <p>
                        <strong>Nombre:</strong>{" "}
                        {clienteCotizacion?.first_name}{" "}
                        {clienteCotizacion?.last_name}
                      </p>

                      <p>
                        <strong>Correo:</strong>{" "}
                        {clienteCotizacion?.email || "No registrado"}
                      </p>

                      <p>
                        <strong>Teléfono:</strong>{" "}
                        {clienteCotizacion?.phone || "No registrado"}
                      </p>
                    </div>

                    <div className="quote-document-section">
                      <h4>Información del viaje</h4>

                      <p>
                        <strong>Destino:</strong>{" "}
                        {detallePaquete?.destination_name}
                      </p>

                      <p>
                        <strong>Paquete:</strong>{" "}
                        {detallePaquete?.name}
                      </p>

                      <p>
                        <strong>Fecha de salida:</strong>{" "}
                        {solicitudCotizacion?.travel_date}
                      </p>

                      <p>
                        <strong>Fecha de retorno:</strong>{" "}
                        {solicitudCotizacion?.return_date}
                      </p>

                      <p>
                        <strong>Duración:</strong>{" "}
                        {detallePaquete?.duration_days} días
                      </p>

                      <p>
                        <strong>Viajeros:</strong>{" "}
                        {solicitudCotizacion?.travelers}
                      </p>
                    </div>

                    <div className="quote-document-section">
                      <h4>Detalle de precios</h4>

                      {cotizacionGenerada.items?.map((item) => (
                        <div className="quote-item" key={item.id}>
                          <div>
                            <strong>{item.description}</strong>
                            <p>
                              {item.is_included
                                ? "Incluido en el paquete"
                                : `${item.quantity} × ${cotizacionGenerada.currency} ${Number(item.unit_price).toFixed(2)}`}
                            </p>
                          </div>

                          <strong>
                            {item.is_included
                              ? "Incluido"
                              : `${cotizacionGenerada.currency} ${Number(item.subtotal).toFixed(2)}`}
                          </strong>
                        </div>
                      ))}

                      <div className="quote-summary-row">
                        <span>Subtotal</span>
                        <strong>
                          {cotizacionGenerada.currency}{" "}
                          {Number(cotizacionGenerada.subtotal).toFixed(2)}
                        </strong>
                      </div>

                      <div className="quote-summary-row">
                        <span>Descuento</span>
                        <strong>
                          {cotizacionGenerada.currency}{" "}
                          {Number(cotizacionGenerada.discount).toFixed(2)}
                        </strong>
                      </div>

                      <div className="quote-total">
                        <span>Total de la cotización</span>
                        <strong>
                          {cotizacionGenerada.currency}{" "}
                          {Number(cotizacionGenerada.total).toFixed(2)}
                        </strong>
                      </div>
                    </div>

                    <p className="quote-disclaimer">
                      Esta cotización es referencial y corresponde a una
                      demostración académica. No representa una reserva
                      ni un pago confirmado.
                    </p>

                    <div className="quote-actions">
                      <button
                        type="button"
                        className="modal-confirm-button"
                        onClick={imprimirCotizacion}
                      >
                        Imprimir / Guardar PDF
                      </button>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        )}


        <section className="ai-banner" id="asistente">
          <div className="ai-banner-content">
            <span className="eyebrow">
              <Sparkles size={15} /> TU ASISTENTE INTELIGENTE
            </span>

            <h2>Diseñemos tu próximo viaje.</h2>

            <p>
              Cuéntanos qué destino quieres conocer, cuánto deseas gastar
              y qué experiencias te gustaría disfrutar.
            </p>

            <form
              className="ai-form"
              onSubmit={buscarRecomendacionesIA}
            >
              <div className="form-field">
                <label htmlFor="destinoIA">Destino</label>
                <select
                  id="destinoIA"
                  value={destinoIA}
                  onChange={(e) => setDestinoIA(e.target.value)}
                >
                  <option value="">Cualquier destino</option>
                  {destinos.map((destino) => (
                    <option key={destino.id} value={destino.name}>
                      {destino.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label htmlFor="fechaViajeIA">Fecha de salida</label>
                <input
                  id="fechaViajeIA"
                  type="date"
                  min={new Date().toLocaleDateString("en-CA")}
                  value={fechaViajeIA}
                  onChange={(e) => setFechaViajeIA(e.target.value)}
                  required
                />
              </div>

              <div className="form-grid">
                <div className="form-field">
                  <label htmlFor="presupuestoIA">
                    Presupuesto total (S/)
                  </label>
                  <input
                    id="presupuestoIA"
                    type="number"
                    min="0.01"
                    step="0.01"
                    placeholder="Ej. 3000"
                    value={presupuestoIA}
                    onChange={(e) => setPresupuestoIA(e.target.value)}
                  />
                </div>

                <div className="form-field">
                  <label htmlFor="viajerosIA">Cantidad de viajeros</label>
                  <input
                    id="viajerosIA"
                    type="number"
                    min="1"
                    max="50"
                    required
                    value={viajerosIA}
                    onChange={(e) => setViajerosIA(e.target.value)}
                  />
                </div>
              </div>

              <div className="form-field">
                <label htmlFor="preferenciasIA">
                  ¿Qué experiencias buscas?
                </label>
                <textarea
                  id="preferenciasIA"
                  rows="3"
                  maxLength="500"
                  placeholder="Ej. Aventura, cultura, naturaleza y gastronomía..."
                  value={preferenciasIA}
                  onChange={(e) => setPreferenciasIA(e.target.value)}
                />
              </div>

              {errorRecomendaciones && (
                <p className="error-message">
                  {errorRecomendaciones}
                </p>
              )}

              <button
                type="submit"
                className="primary-button"
                disabled={cargandoRecomendaciones}
              >
                <Sparkles size={18} />
                {cargandoRecomendaciones
                  ? "Buscando paquetes..."
                  : "Encontrar mi viaje ideal"}
                <ArrowRight size={18} />
              </button>
            </form>
          </div>

          <div className="ai-illustration">
            <Sparkles size={100} strokeWidth={1} />
          </div>


        </section>

        {modalRecomendacionesAbierto && recomendaciones && (
          <div
            className="modal-overlay ai-recommendations-overlay"
            onClick={() => setModalRecomendacionesAbierto(false)}
          >
            <div
              className="package-modal ai-recommendations-modal"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header ai-recommendations-header">
                <div>
                  <span className="section-label">
                    <Sparkles size={14} /> RESULTADOS DEL ASISTENTE
                  </span>

                  <h2>Recomendaciones para tu viaje</h2>

                  <p>{recomendaciones.message}</p>
                </div>

                <div className="ai-modal-header-actions">
                  <span className="ai-mode">
                    {recomendaciones.mode === "gemini"
                      ? "Gemini AI"
                      : "Modo simulado"}
                  </span>

                  <button
                    className="modal-close"
                    type="button"
                    onClick={() => setModalRecomendacionesAbierto(false)}
                    aria-label="Cerrar recomendaciones"
                  >
                    <X size={22} />
                  </button>
                </div>
              </div>

              <div className="ai-modal-body">
                {recomendaciones.recommendations.length > 0 ? (
                  <div className="ai-modal-package-grid">
                    {recomendaciones.recommendations.map((paquete) => (
                      <article
                        className="package-card ai-modal-package-card"
                        key={paquete.package_id}
                      >
                        <div className="package-icon">
                          <Compass size={24} />
                        </div>

                        <span>{paquete.destination_name}</span>

                        <h3>{paquete.package_name}</h3>

                        <p>{paquete.description}</p>

                        <div className="package-bottom">
                          <div>
                            <small>Precio por persona</small>
                            <strong>
                              {paquete.currency}{" "}
                              {Number(paquete.price_per_person).toFixed(2)}
                            </strong>
                          </div>

                          <span className="package-duration">
                            {paquete.duration_days} días
                          </span>
                        </div>

                        <div className="package-bottom">
                          <div>
                            <small>Costo estimado total</small>
                            <strong>
                              {paquete.currency}{" "}
                              {Number(paquete.estimated_total).toFixed(2)}
                            </strong>
                          </div>
                        </div>

                        <div className="ai-recommendation-reason">
                          <strong>
                            <Sparkles size={15} />
                            ¿Por qué te lo recomendamos?
                          </strong>

                          <p>{paquete.reason}</p>
                        </div>

                        <button
                          type="button"
                          className="select-package-button"
                          onClick={() =>
                            seleccionarPaqueteRecomendado(paquete)
                          }
                        >
                          Seleccionar este paquete
                          <ArrowRight size={17} />
                        </button>
                      </article>
                    ))}
                  </div>
                ) : (
                  <div className="ai-empty-results">
                    <Compass size={38} />
                    <h3>No encontramos paquetes</h3>
                    <p>
                      No encontramos paquetes que coincidan con tus criterios.
                      Intenta modificar tu presupuesto o tus preferencias.
                    </p>
                  </div>
                )}

                <div className="ai-modal-footer">
                  <Sparkles size={14} />
                  Motor de recomendaciones:{" "}
                  {recomendaciones.mode === "gemini"
                    ? "Google Gemini"
                    : "Sistema de recomendaciones simulado"}
                </div>
              </div>
            </div>
          </div>
        )}

      </main>

      <section className="quotes-section" id="mis-cotizaciones">
        <div className="quotes-container">
          <div className="quotes-heading">
            <span className="eyebrow">GESTIÓN DE VIAJES</span>
            <h2>Mis cotizaciones</h2>
            <p>Consulta tus cotizaciones y confirma la que deseas aceptar.</p>
          </div>

          {mensajeCotizaciones && (
            <div className="quotes-success">
              {mensajeCotizaciones}
            </div>
          )}

          {errorListaCotizaciones && (
            <div className="quotes-error">
              {errorListaCotizaciones}
            </div>
          )}

          {cargandoCotizaciones ? (
            <p>Cargando cotizaciones...</p>
          ) : cotizaciones.length === 0 ? (
            <div className="quotes-empty">
              <Compass size={35} />
              <h3>Aún no tienes cotizaciones</h3>
              <p>Cuando generes una cotización, aparecerá aquí.</p>
            </div>
          ) : (
            <div className="quotes-grid">
              {cotizaciones.map((cotizacion) => (
                <article className="quote-card" key={cotizacion.id}>
                  <div className="quote-card-header">
                    <strong>{cotizacion.quote_number}</strong>

                    <span className={`quote-status ${cotizacion.status}`}>
                      {cotizacion.status === "accepted"
                        ? "Aceptada"
                        : cotizacion.status === "rejected"
                          ? "Rechazada"
                          : cotizacion.status === "expired"
                            ? "Vencida"
                            : cotizacion.status === "sent"
                              ? "Enviada"
                              : "Borrador"}
                    </span>
                  </div>

                  <div className="quote-card-price">
                    {cotizacion.currency}{" "}
                    {Number(cotizacion.total).toFixed(2)}
                  </div>

                  <p>
                    Solicitud de viaje: #{cotizacion.travel_request_id}
                  </p>

                  <p>
                    Fecha:{" "}
                    {new Date(cotizacion.created_at).toLocaleDateString("es-PE")}
                  </p>

                  {cotizacion.status === "draft" ||
                    cotizacion.status === "sent" ? (
                    <button
                      className="quote-accept-button"
                      disabled={aceptandoId === cotizacion.id}
                      onClick={() =>
                        manejarAceptacionCotizacion(cotizacion.id)
                      }
                    >
                      {aceptandoId === cotizacion.id
                        ? "Procesando..."
                        : "Aceptar cotización"}
                    </button>
                  ) : cotizacion.status === "accepted" ? (
                    <div className="quote-accepted-message">
                      <span>✓</span> Cotización aceptada
                    </div>
                  ) : (
                    <p>Esta cotización no está disponible para aceptación.</p>
                  )}
                </article>
              ))}
            </div>
          )}
        </div>
      </section>

      <footer className="footer">
        <a href="#" className="brand">
          <span className="brand-icon"><Compass size={22} /></span>
          <span>TravelSmart <strong>AI</strong></span>
        </a>
        <p>Descubre el Perú de una manera inteligente.</p>
        <span>© 2026 TravelSmart AI</span>
      </footer>
    </div>
  );
}

export default App;
