// SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
// SPDX-License-Identifier: MIT
// https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80

(function () {
  "use strict";

  const CLAVES_STORAGE = {
    carrito: "tinta_papel_carrito",
    cupon: "tinta_papel_cupon",
    sesion: "tinta_papel_sesion",
    pedidos: "tinta_papel_pedidos",
  };

  const USUARIO_DEMO = {
    correo: "demo@ejemplo.com",
    contrasena: "demo1234",
    nombre: "Persona Demo",
  };

  const TITULOS_VISTA = {
    catalogo: "Catálogo de papelería",
    carrito: "Tu carrito de compras",
    pago: "Pago simulado (demostración)",
    confirmacion: "Pedido confirmado",
    sesion: "Mi cuenta de prueba",
  };

  const logica = window.LogicaTienda;
  const parametrosUrl = new URLSearchParams(window.location.search);
  const modoBugs = parametrosUrl.get("bugs") === "1";

  const estado = {
    productos: [],
    errorCatalogo: false,
    termino: "",
    categoria: "Todas",
    carrito: [],
    cupon: "",
    sesion: null,
    pedidos: [],
    vistaActual: "catalogo",
    productoActivo: null,
    ultimoDisparadorModal: null,
  };

  function esObjetoPlano(valor) {
    return Boolean(valor && typeof valor === "object" && !Array.isArray(valor));
  }

  function leerStorage(clave, defecto) {
    try {
      const crudo = window.localStorage.getItem(clave);
      return crudo ? JSON.parse(crudo) : defecto;
    } catch (_err) {
      return defecto;
    }
  }

  function guardarStorage(clave, valor) {
    try {
      window.localStorage.setItem(clave, JSON.stringify(valor));
    } catch (_err) {
      // Ignora si el almacenamiento local no está disponible.
    }
  }

  function sanearCarrito(crudo) {
    if (!Array.isArray(crudo)) {
      return [];
    }
    return crudo
      .filter(function (item) {
        return (
          esObjetoPlano(item) &&
          typeof item.id === "string" &&
          item.id.trim().length > 0 &&
          typeof item.nombre === "string" &&
          item.nombre.trim().length > 0 &&
          typeof item.precio === "number" &&
          Number.isFinite(item.precio) &&
          item.precio > 0 &&
          Number.isInteger(item.cantidad) &&
          item.cantidad >= 1
        );
      })
      .map(function (item) {
        return {
          id: item.id.trim(),
          nombre: item.nombre.trim(),
          precio: item.precio,
          cantidad: item.cantidad,
        };
      });
  }

  function sanearCupon(crudo) {
    return typeof crudo === "string" ? crudo.trim().toUpperCase() : "";
  }

  function sanearSesion(crudo) {
    if (
      !esObjetoPlano(crudo) ||
      typeof crudo.correo !== "string" ||
      !crudo.correo.trim() ||
      typeof crudo.nombre !== "string" ||
      !crudo.nombre.trim()
    ) {
      return null;
    }
    return {
      correo: crudo.correo.trim(),
      nombre: crudo.nombre.trim(),
    };
  }

  function sanearPedidos(crudo) {
    if (!Array.isArray(crudo)) {
      return [];
    }
    return crudo.filter(function (pedido) {
      return (
        esObjetoPlano(pedido) &&
        typeof pedido.numero === "string" &&
        pedido.numero.trim().length > 0 &&
        esObjetoPlano(pedido.totales) &&
        typeof pedido.totales.total === "number" &&
        Number.isFinite(pedido.totales.total)
      );
    });
  }

  function escaparXml(texto) {
    return String(texto || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function dibujarIconoProducto(icono, color) {
    switch (icono) {
      case "cuaderno":
        return [
          '<rect x="104" y="26" width="112" height="148" rx="10" fill="' + color + '"/>',
          '<rect x="116" y="26" width="12" height="148" fill="#1E242B" fill-opacity="0.22"/>',
          '<rect x="196" y="26" width="8" height="148" fill="#1E242B" fill-opacity="0.35"/>',
          '<circle cx="144" cy="64" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<circle cx="160" cy="64" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<circle cx="176" cy="64" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<circle cx="144" cy="82" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<circle cx="160" cy="82" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<circle cx="176" cy="82" r="2.2" fill="#FAF8F4" fill-opacity="0.8"/>',
          '<rect x="136" y="106" width="48" height="32" rx="4" fill="#FAF8F4"/>',
        ].join("");
      case "libreta":
        return [
          '<rect x="116" y="38" width="88" height="124" rx="14" fill="' + color + '"/>',
          '<line x1="130" y1="42" x2="130" y2="158" stroke="#FAF8F4" stroke-width="2" stroke-dasharray="6 5"/>',
          '<rect x="142" y="72" width="48" height="34" rx="5" fill="#FAF8F4"/>',
          '<line x1="150" y1="84" x2="182" y2="84" stroke="' + color + '" stroke-width="2.5"/>',
          '<line x1="150" y1="95" x2="174" y2="95" stroke="' + color + '" stroke-width="2.5"/>',
        ].join("");
      case "bitacora":
        return [
          '<rect x="96" y="24" width="128" height="148" rx="8" fill="' + color + '"/>',
          '<rect x="96" y="24" width="22" height="148" rx="4" fill="#1E242B" fill-opacity="0.28"/>',
          '<polygon points="184,172 198,172 198,192 191,185 184,192" fill="#D9A74A"/>',
          '<rect x="132" y="56" width="72" height="44" rx="5" fill="#FAF8F4" fill-opacity="0.95"/>',
          '<line x1="142" y1="72" x2="194" y2="72" stroke="' + color + '" stroke-width="3"/>',
          '<line x1="142" y1="86" x2="180" y2="86" stroke="' + color + '" stroke-width="3"/>',
        ].join("");
      case "pluma":
        return [
          '<g transform="rotate(-24 160 100)">',
          '<rect x="76" y="90" width="142" height="20" rx="10" fill="' + color + '"/>',
          '<rect x="96" y="88" width="52" height="4" rx="2" fill="#D9A74A"/>',
          '<rect x="180" y="90" width="28" height="20" fill="#4A5562"/>',
          '<polygon points="218,92 248,100 218,108" fill="#FAF8F4" stroke="' + color + '" stroke-width="2"/>',
          '<circle cx="248" cy="100" r="2.5" fill="#1E242B"/>',
          "</g>",
          '<path d="M90 156 Q 140 138, 185 154 T 258 144" fill="none" stroke="' + color + '" stroke-width="3" stroke-linecap="round"/>',
        ].join("");
      case "plumones":
        return [
          '<rect x="86" y="42" width="20" height="118" rx="5" fill="#E6A59A"/>',
          '<rect x="112" y="42" width="20" height="118" rx="5" fill="#E8C688"/>',
          '<rect x="138" y="42" width="20" height="118" rx="5" fill="#A9C9B8"/>',
          '<rect x="164" y="42" width="20" height="118" rx="5" fill="#9EB9D4"/>',
          '<rect x="190" y="42" width="20" height="118" rx="5" fill="#C4B0D6"/>',
          '<rect x="216" y="42" width="20" height="118" rx="5" fill="' + color + '"/>',
          '<rect x="86" y="42" width="150" height="24" rx="4" fill="#1E242B" fill-opacity="0.14"/>',
        ].join("");
      case "portaminas":
        return [
          '<g transform="rotate(-22 160 100)">',
          '<rect x="74" y="92" width="14" height="16" rx="3" fill="#B85038"/>',
          '<rect x="88" y="91" width="132" height="18" rx="4" fill="' + color + '"/>',
          '<rect x="176" y="91" width="32" height="18" fill="#CBD5E1"/>',
          '<line x1="184" y1="91" x2="184" y2="109" stroke="' + color + '" stroke-width="2"/>',
          '<line x1="192" y1="91" x2="192" y2="109" stroke="' + color + '" stroke-width="2"/>',
          '<line x1="200" y1="91" x2="200" y2="109" stroke="' + color + '" stroke-width="2"/>',
          '<polygon points="220,91 244,100 220,109" fill="#94A3B8"/>',
          '<line x1="244" y1="100" x2="256" y2="100" stroke="#1E242B" stroke-width="2"/>',
          "</g>",
        ].join("");
      case "estuche":
        return [
          '<rect x="66" y="64" width="188" height="84" rx="22" fill="' + color + '"/>',
          '<line x1="80" y1="84" x2="240" y2="84" stroke="#FAF8F4" stroke-width="3" stroke-dasharray="6 4"/>',
          '<rect x="224" y="76" width="22" height="14" rx="4" fill="#D9A74A"/>',
          '<line x1="84" y1="132" x2="236" y2="132" stroke="#1E242B" stroke-opacity="0.2" stroke-width="2" stroke-dasharray="5 5"/>',
        ].join("");
      case "organizador":
        return [
          '<rect x="86" y="42" width="24" height="62" rx="4" fill="#2E6F5E"/>',
          '<rect x="116" y="54" width="10" height="50" rx="3" fill="#B85038"/>',
          '<rect x="130" y="48" width="10" height="56" rx="3" fill="#3D5A80"/>',
          '<rect x="74" y="88" width="172" height="78" rx="8" fill="' + color + '"/>',
          '<rect x="86" y="100" width="66" height="54" rx="4" fill="#FAF8F4" fill-opacity="0.22"/>',
          '<rect x="162" y="100" width="72" height="24" rx="4" fill="#FAF8F4" fill-opacity="0.32"/>',
          '<rect x="162" y="130" width="72" height="24" rx="4" fill="#FAF8F4" fill-opacity="0.22"/>',
        ].join("");
      case "separadores":
        return [
          '<rect x="84" y="42" width="32" height="114" rx="8" fill="' + color + '"/>',
          '<rect x="124" y="50" width="32" height="106" rx="8" fill="#2E6F5E"/>',
          '<rect x="164" y="42" width="32" height="114" rx="8" fill="#B85038"/>',
          '<rect x="204" y="50" width="32" height="106" rx="8" fill="#8C6239"/>',
          '<circle cx="100" cy="70" r="6" fill="#FAF8F4"/>',
          '<circle cx="140" cy="78" r="6" fill="#FAF8F4"/>',
          '<circle cx="180" cy="70" r="6" fill="#FAF8F4"/>',
          '<circle cx="220" cy="78" r="6" fill="#FAF8F4"/>',
        ].join("");
      case "notas":
        return [
          '<rect x="76" y="54" width="90" height="90" rx="6" fill="#E6D5C3"/>',
          '<rect x="104" y="46" width="90" height="90" rx="6" fill="#D5BDAF"/>',
          '<rect x="134" y="56" width="90" height="90" rx="6" fill="' + color + '"/>',
          '<polygon points="204,146 224,146 224,126" fill="#FAF8F4" fill-opacity="0.65"/>',
          '<line x1="148" y1="84" x2="206" y2="84" stroke="#FAF8F4" stroke-width="3"/>',
          '<line x1="148" y1="100" x2="196" y2="100" stroke="#FAF8F4" stroke-width="3"/>',
        ].join("");
      case "washi":
        return [
          '<circle cx="110" cy="104" r="34" fill="' + color + '"/>',
          '<circle cx="110" cy="104" r="15" fill="#F2EDE4"/>',
          '<circle cx="164" cy="96" r="34" fill="#B85038"/>',
          '<circle cx="164" cy="96" r="15" fill="#F2EDE4"/>',
          '<circle cx="218" cy="104" r="34" fill="#2E6F5E"/>',
          '<circle cx="218" cy="104" r="15" fill="#F2EDE4"/>',
          '<rect x="88" y="148" width="144" height="14" rx="3" fill="' + color + '" fill-opacity="0.75"/>',
        ].join("");
      case "planificador":
        return [
          '<rect x="64" y="42" width="192" height="120" rx="8" fill="#FAF8F4" stroke="' + color + '" stroke-width="4"/>',
          '<rect x="64" y="42" width="192" height="26" rx="6" fill="' + color + '"/>',
          '<line x1="102" y1="68" x2="102" y2="162" stroke="#D9D0C3" stroke-width="2"/>',
          '<line x1="140" y1="68" x2="140" y2="162" stroke="#D9D0C3" stroke-width="2"/>',
          '<line x1="178" y1="68" x2="178" y2="162" stroke="#D9D0C3" stroke-width="2"/>',
          '<line x1="216" y1="68" x2="216" y2="162" stroke="#D9D0C3" stroke-width="2"/>',
          '<line x1="64" y1="102" x2="256" y2="102" stroke="#D9D0C3" stroke-width="2"/>',
          '<line x1="64" y1="132" x2="256" y2="132" stroke="#D9D0C3" stroke-width="2"/>',
        ].join("");
      default:
        return [
          '<rect x="88" y="34" width="144" height="132" rx="12" fill="' + color + '"/>',
          '<rect x="116" y="72" width="88" height="44" rx="6" fill="#FAF8F4"/>',
        ].join("");
    }
  }

  function generarIlustracionSvg(producto) {
    const color = producto.color || "#9E3B24";
    const sku = escaparXml(producto.sku || "TP");
    const cuerpoIcono = dibujarIconoProducto(producto.icono, color);
    const svg = [
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">',
      '<rect width="320" height="200" rx="14" fill="#F2EDE4"/>',
      cuerpoIcono,
      '<rect x="14" y="14" width="60" height="22" rx="11" fill="#FAF8F4" stroke="#D9D0C3"/>',
      '<text x="44" y="29" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="#1E242B">' +
        sku +
        "</text>",
      "</svg>",
    ].join("");
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  function mostrarMensajeEstado(texto) {
    const caja = document.getElementById("mensaje-estado");
    caja.textContent = texto;
    caja.classList.remove("oculto");
  }

  function ocultarMensajeEstado() {
    const caja = document.getElementById("mensaje-estado");
    caja.textContent = "";
    caja.classList.add("oculto");
  }

  function sincronizarStorage() {
    guardarStorage(CLAVES_STORAGE.carrito, estado.carrito);
    guardarStorage(CLAVES_STORAGE.cupon, estado.cupon);
    guardarStorage(CLAVES_STORAGE.sesion, estado.sesion);
    guardarStorage(CLAVES_STORAGE.pedidos, estado.pedidos);
  }

  function obtenerTotalArticulos() {
    return estado.carrito.reduce(function (acc, item) {
      return acc + Number(item.cantidad);
    }, 0);
  }

  function actualizarEncabezado() {
    const contador = document.querySelector('[data-testid="contador-carrito"]');
    contador.textContent = String(obtenerTotalArticulos());

    const botonesNav = document.querySelectorAll(".nav-btn");
    botonesNav.forEach(function (btn) {
      const esActual = btn.dataset.vista === estado.vistaActual;
      btn.classList.toggle("activo", esActual);
      if (esActual) {
        btn.setAttribute("aria-current", "page");
      } else {
        btn.removeAttribute("aria-current");
      }
    });

    const btnSesion = document.querySelector('[data-testid="nav-sesion"]');
    btnSesion.textContent = estado.sesion ? "Mi cuenta (activa)" : "Mi cuenta";
  }

  function limpiarEstadoCuponUI() {
    const inputCupon = document.getElementById("cupon-input");
    const msgCupon = document.getElementById("cupon-mensaje");
    const btnQuitarCupon = document.getElementById("quitar-cupon");
    if (inputCupon) {
      inputCupon.value = "";
    }
    if (msgCupon) {
      msgCupon.textContent = "";
      msgCupon.className = "cupon-mensaje";
    }
    if (btnQuitarCupon) {
      btnQuitarCupon.classList.add("oculto");
    }
  }

  function obtenerStockProducto(idProducto) {
    const producto = estado.productos.find(function (p) {
      return p.id === idProducto;
    });
    if (!producto) {
      return null;
    }
    return Math.max(1, Math.floor(Number(producto.stock) || 1));
  }

  function obtenerEnfocablesModal(modal) {
    return Array.from(
      modal.querySelectorAll(
        'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
      )
    ).filter(function (el) {
      return !el.classList.contains("oculto") && el.offsetParent !== null;
    });
  }

  function cambiarVista(nombreVista) {
    estado.vistaActual = nombreVista;

    const secciones = ["catalogo", "carrito", "pago", "confirmacion", "sesion"];
    secciones.forEach(function (vista) {
      const el = document.getElementById("vista-" + vista);
      el.classList.toggle("oculto", vista !== nombreVista);
    });

    const titulo = document.getElementById("titulo-pagina");
    titulo.textContent = TITULOS_VISTA[nombreVista] || TITULOS_VISTA.catalogo;

    actualizarEncabezado();

    if (nombreVista === "carrito") {
      renderizarCarrito();
    } else if (nombreVista === "pago") {
      renderizarPago();
    } else if (nombreVista === "sesion") {
      renderizarSesion();
    }

    // Si el elemento que tenía foco quedó oculto al cambiar de vista, mueve foco al contenido principal.
    const activo = document.activeElement;
    if (activo && activo.closest && activo.closest(".vista.oculto")) {
      const principal = document.getElementById("contenido-principal");
      if (principal) {
        principal.focus();
      }
    }
  }

  function agregarAlCarrito(idProducto, cantidad) {
    const producto = estado.productos.find(function (p) {
      return p.id === idProducto;
    });
    if (!producto) {
      return false;
    }

    const incremento = Number(cantidad);
    if (!Number.isInteger(incremento) || incremento < 1) {
      return false;
    }

    const stockMax = obtenerStockProducto(idProducto);
    const existente = estado.carrito.find(function (item) {
      return item.id === idProducto;
    });
    const actual = existente ? existente.cantidad : 0;

    if (stockMax !== null && actual + incremento > stockMax) {
      mostrarMensajeEstado(
        "Alcanzaste el stock disponible (" + stockMax + ") para «" + producto.nombre + "»."
      );
      return false;
    }

    if (existente) {
      existente.cantidad += incremento;
    } else {
      estado.carrito.push({
        id: producto.id,
        nombre: producto.nombre,
        precio: producto.precio,
        cantidad: incremento,
      });
    }

    sincronizarStorage();
    actualizarEncabezado();
    mostrarMensajeEstado("Se agregó «" + producto.nombre + "» al carrito.");
    return true;
  }

  function cambiarCantidadCarrito(idProducto, delta) {
    if (!Number.isInteger(delta) || delta === 0) {
      return;
    }
    const indice = estado.carrito.findIndex(function (item) {
      return item.id === idProducto;
    });
    if (indice === -1) {
      return;
    }

    const stockMax = obtenerStockProducto(idProducto);
    const nuevaCantidad = estado.carrito[indice].cantidad + delta;

    if (nuevaCantidad <= 0) {
      estado.carrito.splice(indice, 1);
    } else if (delta > 0 && stockMax !== null && nuevaCantidad > stockMax) {
      estado.carrito[indice].cantidad = stockMax;
      mostrarMensajeEstado(
        "Solo hay " + stockMax + " unidades disponibles de «" + estado.carrito[indice].nombre + "»."
      );
    } else {
      estado.carrito[indice].cantidad = nuevaCantidad;
    }

    if (estado.carrito.length === 0) {
      estado.cupon = "";
      limpiarEstadoCuponUI();
    }

    sincronizarStorage();
    actualizarEncabezado();
    renderizarCarrito();
  }

  function eliminarDelCarrito(idProducto) {
    estado.carrito = estado.carrito.filter(function (item) {
      return item.id !== idProducto;
    });

    if (estado.carrito.length === 0) {
      estado.cupon = "";
      limpiarEstadoCuponUI();
    }

    sincronizarStorage();
    actualizarEncabezado();
    renderizarCarrito();
  }

  function renderizarCatalogo() {
    const grid = document.getElementById("grid-productos");
    const vacio = document.getElementById("catalogo-vacio");
    const errorEl = document.getElementById("catalogo-error");
    const contador = document.querySelector('[data-testid="contador-resultados"]');

    grid.innerHTML = "";

    if (estado.errorCatalogo) {
      vacio.classList.add("oculto");
      errorEl.classList.remove("oculto");
      contador.textContent = "No fue posible cargar el catálogo.";
      return;
    }

    errorEl.classList.add("oculto");

    const filtrados = logica.filtrarProductos(
      estado.productos,
      estado.termino,
      estado.categoria
    );

    contador.textContent =
      "Mostrando " + filtrados.length + " de " + estado.productos.length + " productos.";

    if (filtrados.length === 0) {
      vacio.classList.remove("oculto");
      return;
    }

    vacio.classList.add("oculto");

    filtrados.forEach(function (producto) {
      const articulo = document.createElement("article");
      articulo.className = "tarjeta-producto";
      articulo.setAttribute("data-testid", "tarjeta-producto-" + producto.id);

      const imgWrap = document.createElement("div");
      imgWrap.className = "tarjeta-imagen-wrap";
      const img = document.createElement("img");
      img.src = generarIlustracionSvg(producto);
      img.alt = "Ilustración de " + producto.nombre;
      img.width = 320;
      img.height = 200;
      imgWrap.appendChild(img);

      const cuerpo = document.createElement("div");
      cuerpo.className = "tarjeta-cuerpo";

      const badge = document.createElement("span");
      badge.className = "etiqueta-categoria";
      badge.textContent = producto.categoria;

      const titulo = document.createElement("h3");
      titulo.className = "tarjeta-titulo";
      titulo.textContent = producto.nombre;

      const desc = document.createElement("p");
      desc.className = "tarjeta-descripcion";
      desc.textContent = producto.descripcion;

      const pie = document.createElement("div");
      pie.className = "tarjeta-pie";

      const precio = document.createElement("span");
      precio.className = "tarjeta-precio";
      precio.textContent = logica.formatearMoneda(producto.precio);

      const acciones = document.createElement("div");
      acciones.className = "tarjeta-acciones";

      const btnVer = document.createElement("button");
      btnVer.type = "button";
      btnVer.className = "btn btn-secundario btn-chico";
      btnVer.setAttribute("data-testid", "ver-detalle-" + producto.id);
      btnVer.textContent = "Ver detalle";
      btnVer.addEventListener("click", function () {
        abrirDetalleProducto(producto.id, btnVer);
      });

      const btnAgregar = document.createElement("button");
      btnAgregar.type = "button";
      btnAgregar.className = "btn btn-primario btn-chico";
      btnAgregar.setAttribute("data-testid", "agregar-producto-" + producto.id);
      btnAgregar.textContent = "Agregar";
      btnAgregar.addEventListener("click", function () {
        agregarAlCarrito(producto.id, 1);
      });

      acciones.appendChild(btnVer);
      acciones.appendChild(btnAgregar);
      pie.appendChild(precio);
      pie.appendChild(acciones);

      cuerpo.appendChild(badge);
      cuerpo.appendChild(titulo);
      cuerpo.appendChild(desc);
      cuerpo.appendChild(pie);

      articulo.appendChild(imgWrap);
      articulo.appendChild(cuerpo);
      grid.appendChild(articulo);
    });
  }

  function abrirDetalleProducto(idProducto, elementoDisparador) {
    const producto = estado.productos.find(function (p) {
      return p.id === idProducto;
    });
    if (!producto) {
      return;
    }

    estado.productoActivo = producto;
    estado.ultimoDisparadorModal = elementoDisparador || null;

    const modal = document.getElementById("modal-detalle");
    const img = document.getElementById("detalle-imagen");
    img.src = generarIlustracionSvg(producto);
    img.alt = "Vista detallada de " + producto.nombre;

    document.getElementById("detalle-categoria").textContent = producto.categoria;
    document.getElementById("detalle-titulo").textContent = producto.nombre;
    document.getElementById("detalle-sku").textContent =
      "SKU: " + producto.sku + " · Disponibles: " + producto.stock;
    document.getElementById("detalle-precio").textContent = logica.formatearMoneda(producto.precio);
    document.getElementById("detalle-descripcion").textContent = producto.descripcion;

    const cantidadInput = document.getElementById("detalle-cantidad");
    cantidadInput.value = "1";
    cantidadInput.min = "1";
    cantidadInput.step = "1";
    cantidadInput.max = String(producto.stock);
    cantidadInput.removeAttribute("aria-invalid");
    document.getElementById("detalle-error").textContent = "";

    modal.classList.remove("oculto");
    document.getElementById("detalle-cerrar").focus();
  }

  function cerrarDetalleProducto() {
    const modal = document.getElementById("modal-detalle");
    modal.classList.add("oculto");
    estado.productoActivo = null;
    if (estado.ultimoDisparadorModal && typeof estado.ultimoDisparadorModal.focus === "function") {
      estado.ultimoDisparadorModal.focus();
    }
  }

  function renderizarCarrito() {
    const vacio = document.getElementById("carrito-vacio");
    const contenido = document.getElementById("carrito-contenido");
    const lista = document.getElementById("lista-carrito");

    if (estado.carrito.length === 0) {
      vacio.classList.remove("oculto");
      contenido.classList.add("oculto");
      return;
    }

    vacio.classList.add("oculto");
    contenido.classList.remove("oculto");

    lista.innerHTML = "";
    estado.carrito.forEach(function (item) {
      const li = document.createElement("li");
      li.className = "item-carrito";
      li.setAttribute("data-testid", "item-carrito-" + item.id);

      const info = document.createElement("div");
      info.className = "item-info";

      const nombre = document.createElement("h3");
      nombre.className = "item-nombre";
      nombre.textContent = item.nombre;

      const unitario = document.createElement("p");
      unitario.className = "item-unitario";
      unitario.textContent = "Precio unitario: " + logica.formatearMoneda(item.precio);

      info.appendChild(nombre);
      info.appendChild(unitario);

      const controles = document.createElement("div");
      controles.className = "item-controles";

      const btnMenos = document.createElement("button");
      btnMenos.type = "button";
      btnMenos.className = "btn-cantidad";
      btnMenos.setAttribute("data-testid", "disminuir-" + item.id);
      btnMenos.setAttribute("aria-label", "Disminuir cantidad de " + item.nombre);
      btnMenos.textContent = "−";
      btnMenos.addEventListener("click", function () {
        cambiarCantidadCarrito(item.id, -1);
      });

      const cantidadSpan = document.createElement("span");
      cantidadSpan.className = "valor-cantidad";
      cantidadSpan.setAttribute("data-testid", "cantidad-" + item.id);
      cantidadSpan.textContent = String(item.cantidad);

      const btnMas = document.createElement("button");
      btnMas.type = "button";
      btnMas.className = "btn-cantidad";
      btnMas.setAttribute("data-testid", "aumentar-" + item.id);
      btnMas.setAttribute("aria-label", "Aumentar cantidad de " + item.nombre);
      btnMas.textContent = "+";
      const stockMax = obtenerStockProducto(item.id);
      if (stockMax !== null && item.cantidad >= stockMax) {
        btnMas.disabled = true;
        btnMas.title = "Stock máximo alcanzado (" + stockMax + ")";
      }
      btnMas.addEventListener("click", function () {
        cambiarCantidadCarrito(item.id, 1);
      });

      const subtotalItem = document.createElement("span");
      subtotalItem.className = "item-subtotal";
      subtotalItem.setAttribute("data-testid", "subtotal-item-" + item.id);
      subtotalItem.textContent = logica.formatearMoneda(item.precio * item.cantidad);

      const btnQuitar = document.createElement("button");
      btnQuitar.type = "button";
      btnQuitar.className = "btn btn-secundario btn-chico";
      btnQuitar.setAttribute("data-testid", "eliminar-" + item.id);
      btnQuitar.textContent = "Quitar";
      btnQuitar.addEventListener("click", function () {
        eliminarDelCarrito(item.id);
      });

      controles.appendChild(btnMenos);
      controles.appendChild(cantidadSpan);
      controles.appendChild(btnMas);
      controles.appendChild(subtotalItem);
      controles.appendChild(btnQuitar);

      li.appendChild(info);
      li.appendChild(controles);
      lista.appendChild(li);
    });

    const totales = logica.calcularTotales(estado.carrito, estado.cupon, {
      modoBugs: modoBugs,
    });

    const avisoEnvio = document.getElementById("aviso-envio");
    if (totales.envioGratis) {
      avisoEnvio.textContent = "¡Tu pedido tiene envío gratis!";
    } else {
      avisoEnvio.textContent =
        "Te faltan " +
        logica.formatearMoneda(totales.faltanteEnvioGratis) +
        " para obtener envío gratis (desde $500.00).";
    }

    document.querySelector('[data-testid="resumen-subtotal"]').textContent = logica.formatearMoneda(
      totales.subtotal
    );
    document.querySelector('[data-testid="resumen-descuento"]').textContent =
      "-" + logica.formatearMoneda(totales.descuento);
    document.querySelector('[data-testid="resumen-envio"]').textContent = totales.envioGratis
      ? "$0.00 (Gratis)"
      : logica.formatearMoneda(totales.envio);
    document.querySelector('[data-testid="resumen-total"]').textContent = logica.formatearMoneda(
      totales.total
    );

    const btnQuitarCupon = document.getElementById("quitar-cupon");
    const msgCupon = document.getElementById("cupon-mensaje");
    if (totales.cuponAplicado) {
      btnQuitarCupon.classList.remove("oculto");
      if (!msgCupon.textContent) {
        const res = logica.validarCupon(totales.cuponAplicado);
        msgCupon.textContent = res.mensaje;
        msgCupon.className = "cupon-mensaje exito";
      }
    } else {
      btnQuitarCupon.classList.add("oculto");
      if (msgCupon.classList.contains("exito")) {
        msgCupon.textContent = "";
        msgCupon.className = "cupon-mensaje";
      }
    }
  }

  function limpiarErroresPago() {
    ["nombre", "correo", "direccion", "cp", "metodo"].forEach(function (campo) {
      const input = document.getElementById("pago-" + campo);
      const span = document.getElementById("error-pago-" + campo);
      if (input) {
        input.removeAttribute("aria-invalid");
      }
      if (span) {
        span.textContent = "";
      }
    });
  }

  function renderizarPago() {
    if (estado.carrito.length === 0) {
      cambiarVista("carrito");
      return;
    }

    limpiarErroresPago();
    const totales = logica.calcularTotales(estado.carrito, estado.cupon, {
      modoBugs: modoBugs,
    });
    document.querySelector('[data-testid="pago-resumen-total"]').textContent =
      logica.formatearMoneda(totales.total);
  }

  function mostrarConfirmacion(pedido) {
    document.querySelector('[data-testid="numero-pedido"]').textContent = pedido.numero;
    document.querySelector('[data-testid="confirmacion-cliente"]').textContent =
      pedido.nombre + " (" + pedido.correo + ")";
    document.querySelector('[data-testid="confirmacion-direccion"]').textContent =
      pedido.direccion + ", C.P. " + pedido.cp;
    document.querySelector('[data-testid="confirmacion-metodo"]').textContent = pedido.metodo;
    document.querySelector('[data-testid="confirmacion-total"]').textContent =
      logica.formatearMoneda(pedido.totales.total);

    const lista = document.getElementById("confirmacion-articulos");
    lista.innerHTML = "";
    pedido.articulos.forEach(function (item) {
      const li = document.createElement("li");
      li.textContent =
        item.nombre +
        " × " +
        item.cantidad +
        " — " +
        logica.formatearMoneda(item.precio * item.cantidad);
      lista.appendChild(li);
    });

    cambiarVista("confirmacion");
  }

  function renderizarSesion() {
    const form = document.getElementById("form-sesion");
    const panelActivo = document.getElementById("panel-usuario-activo");
    const errorEl = document.getElementById("sesion-error");
    errorEl.textContent = "";

    if (estado.sesion) {
      form.classList.add("oculto");
      panelActivo.classList.remove("oculto");
      document.querySelector('[data-testid="usuario-activo"]').textContent =
        "Sesión activa: " + estado.sesion.nombre + " (" + estado.sesion.correo + ")";

      const listaHistorial = document.getElementById("historial-pedidos");
      listaHistorial.innerHTML = "";
      if (estado.pedidos.length === 0) {
        const li = document.createElement("li");
        li.textContent = "Aún no hay pedidos simulados registrados en este navegador.";
        listaHistorial.appendChild(li);
      } else {
        estado.pedidos.forEach(function (pedido) {
          const li = document.createElement("li");
          li.textContent =
            pedido.numero + " — " + logica.formatearMoneda(pedido.totales.total);
          listaHistorial.appendChild(li);
        });
      }
    } else {
      form.classList.remove("oculto");
      panelActivo.classList.add("oculto");
    }
  }

  function registrarEventos() {
    document.getElementById("enlace-marca").addEventListener("click", function (ev) {
      ev.preventDefault();
      ocultarMensajeEstado();
      cambiarVista("catalogo");
    });

    document.querySelectorAll(".nav-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        ocultarMensajeEstado();
        cambiarVista(btn.dataset.vista);
      });
    });

    const buscador = document.getElementById("buscador-input");
    buscador.addEventListener("input", function () {
      estado.termino = buscador.value;
      renderizarCatalogo();
    });

    document.querySelectorAll(".btn-categoria").forEach(function (btn) {
      btn.addEventListener("click", function () {
        estado.categoria = btn.dataset.categoria;
        document.querySelectorAll(".btn-categoria").forEach(function (otro) {
          const activo = otro === btn;
          otro.classList.toggle("activo", activo);
          otro.setAttribute("aria-pressed", String(activo));
        });
        renderizarCatalogo();
      });
    });

    document.getElementById("limpiar-filtros").addEventListener("click", function () {
      estado.termino = "";
      estado.categoria = "Todas";
      buscador.value = "";
      document.querySelectorAll(".btn-categoria").forEach(function (btn) {
        const esTodas = btn.dataset.categoria === "Todas";
        btn.classList.toggle("activo", esTodas);
        btn.setAttribute("aria-pressed", String(esTodas));
      });
      renderizarCatalogo();
    });

    document.getElementById("reintentar-catalogo").addEventListener("click", function () {
      cargarCatalogo();
    });

    document.getElementById("detalle-cerrar").addEventListener("click", cerrarDetalleProducto);
    document.getElementById("modal-detalle").addEventListener("click", function (ev) {
      if (ev.target.id === "modal-detalle") {
        cerrarDetalleProducto();
      }
    });
    document.addEventListener("keydown", function (ev) {
      if (!estado.productoActivo) {
        return;
      }
      if (ev.key === "Escape") {
        cerrarDetalleProducto();
        return;
      }
      if (ev.key === "Tab") {
        const modal = document.getElementById("modal-detalle");
        const enfocables = obtenerEnfocablesModal(modal);
        if (enfocables.length === 0) {
          return;
        }
        const primero = enfocables[0];
        const ultimo = enfocables[enfocables.length - 1];
        if (ev.shiftKey) {
          if (document.activeElement === primero || !modal.contains(document.activeElement)) {
            ev.preventDefault();
            ultimo.focus();
          }
        } else if (document.activeElement === ultimo || !modal.contains(document.activeElement)) {
          ev.preventDefault();
          primero.focus();
        }
      }
    });

    document.getElementById("detalle-cantidad").addEventListener("input", function () {
      this.removeAttribute("aria-invalid");
      document.getElementById("detalle-error").textContent = "";
    });

    document.getElementById("detalle-agregar").addEventListener("click", function () {
      if (!estado.productoActivo) {
        return;
      }
      const cantidadInput = document.getElementById("detalle-cantidad");
      const errorDetalle = document.getElementById("detalle-error");
      const crudo = String(cantidadInput.value || "").trim();

      if (!/^\d+$/.test(crudo) || Number(crudo) < 1) {
        cantidadInput.setAttribute("aria-invalid", "true");
        errorDetalle.textContent = "Ingresa una cantidad entera mayor o igual a 1.";
        cantidadInput.focus();
        return;
      }

      const cantidad = Number(crudo);
      const stockMax = obtenerStockProducto(estado.productoActivo.id);
      const existente = estado.carrito.find(function (item) {
        return item.id === estado.productoActivo.id;
      });
      const enCarrito = existente ? existente.cantidad : 0;
      const disponibles = stockMax !== null ? Math.max(0, stockMax - enCarrito) : cantidad;

      if (stockMax !== null && cantidad > disponibles) {
        cantidadInput.setAttribute("aria-invalid", "true");
        if (disponibles === 0) {
          errorDetalle.textContent =
            "Ya tienes el máximo disponible (" + stockMax + ") de este producto en el carrito.";
        } else {
          errorDetalle.textContent =
            "Solo puedes agregar hasta " +
            disponibles +
            " unidades (stock disponible: " +
            stockMax +
            ").";
        }
        cantidadInput.focus();
        return;
      }

      cantidadInput.removeAttribute("aria-invalid");
      errorDetalle.textContent = "";
      agregarAlCarrito(estado.productoActivo.id, cantidad);
      cerrarDetalleProducto();
    });

    document.getElementById("carrito-ir-catalogo").addEventListener("click", function () {
      cambiarVista("catalogo");
    });

    document.getElementById("form-cupon").addEventListener("submit", function (ev) {
      ev.preventDefault();
      const input = document.getElementById("cupon-input");
      const msg = document.getElementById("cupon-mensaje");
      const resultado = logica.validarCupon(input.value);

      msg.textContent = resultado.mensaje;
      if (resultado.valido) {
        estado.cupon = resultado.codigo;
        msg.className = "cupon-mensaje exito";
        input.value = resultado.codigo;
      } else {
        // Si el nuevo cupón no es válido, se limpia cualquier cupón previo para evitar contradicciones.
        estado.cupon = "";
        msg.className = "cupon-mensaje error";
      }

      sincronizarStorage();
      renderizarCarrito();
    });

    document.getElementById("quitar-cupon").addEventListener("click", function () {
      estado.cupon = "";
      document.getElementById("cupon-input").value = "";
      const msg = document.getElementById("cupon-mensaje");
      msg.textContent = "Cupón eliminado.";
      msg.className = "cupon-mensaje";
      sincronizarStorage();
      renderizarCarrito();
    });

    document.getElementById("ir-a-pago").addEventListener("click", function () {
      ocultarMensajeEstado();
      cambiarVista("pago");
    });

    document.getElementById("volver-carrito").addEventListener("click", function () {
      cambiarVista("carrito");
    });

    document.getElementById("form-pago").addEventListener("submit", function (ev) {
      ev.preventDefault();
      limpiarErroresPago();

      const datos = {
        nombre: document.getElementById("pago-nombre").value,
        correo: document.getElementById("pago-correo").value,
        direccion: document.getElementById("pago-direccion").value,
        cp: document.getElementById("pago-cp").value,
        metodo: document.getElementById("pago-metodo").value,
      };

      const validacion = logica.validarFormularioPago(datos, { modoBugs: modoBugs });
      if (!validacion.valido) {
        const campos = Object.keys(validacion.errores);
        campos.forEach(function (campo) {
          const input = document.getElementById("pago-" + campo);
          const span = document.getElementById("error-pago-" + campo);
          if (input) {
            input.setAttribute("aria-invalid", "true");
          }
          if (span) {
            span.textContent = validacion.errores[campo];
          }
        });
        const primerCampo = document.getElementById("pago-" + campos[0]);
        if (primerCampo) {
          primerCampo.focus();
        }
        return;
      }

      const totales = logica.calcularTotales(estado.carrito, estado.cupon, {
        modoBugs: modoBugs,
      });

      const pedido = {
        numero: logica.generarNumeroPedido(),
        nombre: datos.nombre.trim(),
        correo: datos.correo.trim(),
        direccion: datos.direccion.trim(),
        cp: datos.cp.trim(),
        metodo: datos.metodo,
        articulos: estado.carrito.map(function (item) {
          return Object.assign({}, item);
        }),
        totales: totales,
      };

      estado.pedidos.unshift(pedido);
      estado.carrito = [];
      estado.cupon = "";
      sincronizarStorage();
      actualizarEncabezado();

      document.getElementById("form-pago").reset();
      limpiarEstadoCuponUI();

      mostrarConfirmacion(pedido);
    });

    document.getElementById("volver-catalogo").addEventListener("click", function () {
      ocultarMensajeEstado();
      cambiarVista("catalogo");
    });

    document.getElementById("form-sesion").addEventListener("submit", function (ev) {
      ev.preventDefault();
      const correo = document.getElementById("sesion-correo").value.trim().toLowerCase();
      const contrasena = document.getElementById("sesion-contrasena").value;
      const errorEl = document.getElementById("sesion-error");

      if (correo === USUARIO_DEMO.correo && contrasena === USUARIO_DEMO.contrasena) {
        estado.sesion = {
          correo: USUARIO_DEMO.correo,
          nombre: USUARIO_DEMO.nombre,
        };
        errorEl.textContent = "";
        sincronizarStorage();
        actualizarEncabezado();
        renderizarSesion();
        document.getElementById("form-sesion").reset();
      } else {
        errorEl.textContent =
          "Credenciales incorrectas. Usa demo@ejemplo.com y demo1234 para la cuenta de prueba.";
      }
    });

    document.getElementById("sesion-cerrar").addEventListener("click", function () {
      estado.sesion = null;
      sincronizarStorage();
      actualizarEncabezado();
      renderizarSesion();
    });
  }

  async function cargarCatalogo() {
    try {
      const respuesta = await fetch("datos/productos.json");
      if (!respuesta.ok) {
        throw new Error("No se pudo cargar el catálogo");
      }
      const datos = await respuesta.json();
      if (!Array.isArray(datos)) {
        throw new Error("Formato de catálogo inválido");
      }
      estado.productos = datos;
      estado.errorCatalogo = false;

      // Ajusta cantidades guardadas si exceden el stock del catálogo cargado.
      estado.carrito = estado.carrito.map(function (item) {
        const stockMax = obtenerStockProducto(item.id);
        if (stockMax !== null && item.cantidad > stockMax) {
          return Object.assign({}, item, { cantidad: stockMax });
        }
        return item;
      });
      sincronizarStorage();
    } catch (_err) {
      estado.productos = [];
      estado.errorCatalogo = true;
    }

    actualizarEncabezado();
    renderizarCatalogo();
  }

  async function inicializar() {
    if (modoBugs) {
      document.getElementById("indicador-bugs").classList.remove("oculto");
    }

    estado.carrito = sanearCarrito(leerStorage(CLAVES_STORAGE.carrito, []));
    estado.cupon = sanearCupon(leerStorage(CLAVES_STORAGE.cupon, ""));
    estado.sesion = sanearSesion(leerStorage(CLAVES_STORAGE.sesion, null));
    estado.pedidos = sanearPedidos(leerStorage(CLAVES_STORAGE.pedidos, []));
    sincronizarStorage();

    registrarEventos();
    await cargarCatalogo();
    document.body.setAttribute("data-app-lista", "true");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", inicializar);
  } else {
    inicializar();
  }
})();

// Crédito de autoría en la consola.
console.info('pruebas-e2e-tienda · © 2026 Gaap72 · https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80');
