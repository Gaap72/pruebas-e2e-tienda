// SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
// SPDX-License-Identifier: MIT
// https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80

(function (raiz, fabrica) {
  if (typeof module === "object" && module.exports) {
    module.exports = fabrica();
  } else {
    raiz.LogicaTienda = fabrica();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const UMBRAL_ENVIO_GRATIS = 500;
  const COSTO_ENVIO_ESTANDAR = 75;

  const CUPONES = {
    BIENVENIDA10: {
      codigo: "BIENVENIDA10",
      porcentaje: 10,
      caducado: false,
      descripcion: "10 % de descuento de bienvenida",
    },
    VERANO2024: {
      codigo: "VERANO2024",
      porcentaje: 15,
      caducado: true,
      descripcion: "Promoción de verano 2024 (caducada)",
    },
  };

  function normalizarTexto(texto) {
    return String(texto || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function filtrarProductos(productos, termino, categoria) {
    const consulta = normalizarTexto(termino);
    const cat = String(categoria || "Todas").trim();

    return productos.filter(function (producto) {
      const coincideCategoria = cat === "Todas" || producto.categoria === cat;
      if (!coincideCategoria) {
        return false;
      }
      if (!consulta) {
        return true;
      }
      const textoCompleto = normalizarTexto(
        [producto.nombre, producto.categoria, producto.descripcion, producto.sku].join(" ")
      );
      return textoCompleto.includes(consulta);
    });
  }

  function validarCupon(codigoCrudo) {
    const codigo = String(codigoCrudo || "").trim().toUpperCase();
    if (!codigo) {
      return {
        valido: false,
        codigo: "",
        estado: "vacio",
        mensaje: "Ingresa un código de cupón.",
        porcentaje: 0,
      };
    }

    const cupon = CUPONES[codigo];
    if (!cupon) {
      return {
        valido: false,
        codigo: codigo,
        estado: "invalido",
        mensaje: "El cupón ingresado no es válido.",
        porcentaje: 0,
      };
    }

    if (cupon.caducado) {
      return {
        valido: false,
        codigo: codigo,
        estado: "caducado",
        mensaje: "El cupón " + codigo + " ha caducado.",
        porcentaje: 0,
      };
    }

    return {
      valido: true,
      codigo: cupon.codigo,
      estado: "valido",
      mensaje: "Cupón " + cupon.codigo + " aplicado (" + cupon.porcentaje + " % de descuento).",
      porcentaje: cupon.porcentaje,
    };
  }

  function calcularTotales(articulos, codigoCupon, opciones) {
    const modoBugs = Boolean(opciones && opciones.modoBugs);
    const subtotal = articulos.reduce(function (acumulado, item) {
      return acumulado + Number(item.precio) * Number(item.cantidad);
    }, 0);

    let descuento = 0;
    let cuponAplicado = null;

    if (codigoCupon && subtotal > 0) {
      const resultadoCupon = validarCupon(codigoCupon);
      if (resultadoCupon.valido) {
        cuponAplicado = resultadoCupon.codigo;
        const descuentoBase = Math.round((subtotal * resultadoCupon.porcentaje) / 100 * 100) / 100;
        // Bug intencional #1 (?bugs=1): aplica el descuento del cupón dos veces.
        descuento = modoBugs ? Math.round(descuentoBase * 2 * 100) / 100 : descuentoBase;
      }
    }

    let envio = 0;
    if (subtotal > 0) {
      // Bug intencional #2 (?bugs=1): usa > en vez de >= para el umbral de envío gratis.
      const calificaEnvioGratis = modoBugs
        ? subtotal > UMBRAL_ENVIO_GRATIS
        : subtotal >= UMBRAL_ENVIO_GRATIS;
      envio = calificaEnvioGratis ? 0 : COSTO_ENVIO_ESTANDAR;
    }

    const faltanteEnvioGratis =
      subtotal > 0 && envio > 0 ? Math.max(0, UMBRAL_ENVIO_GRATIS - subtotal) : 0;

    const total = Math.max(0, Math.round((subtotal - descuento + envio) * 100) / 100);

    return {
      subtotal: Math.round(subtotal * 100) / 100,
      descuento: descuento,
      envio: envio,
      total: total,
      cuponAplicado: cuponAplicado,
      envioGratis: subtotal > 0 && envio === 0,
      faltanteEnvioGratis: Math.round(faltanteEnvioGratis * 100) / 100,
    };
  }

  function validarFormularioPago(datos, opciones) {
    const modoBugs = Boolean(opciones && opciones.modoBugs);
    const errores = {};

    const nombre = String(datos.nombre || "").trim();
    const correo = String(datos.correo || "").trim();
    const direccion = String(datos.direccion || "").trim();
    const cp = String(datos.cp || "").trim();
    const metodo = String(datos.metodo || "").trim();

    if (nombre.length < 3) {
      errores.nombre = "Ingresa tu nombre completo (mínimo 3 caracteres).";
    }

    const patronCorreo = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!patronCorreo.test(correo)) {
      errores.correo = "Ingresa un correo electrónico válido.";
    }

    if (direccion.length < 5) {
      errores.direccion = "Ingresa una dirección de envío válida (mínimo 5 caracteres).";
    }

    // Bug intencional #3 (?bugs=1): omite la validación estricta de 5 dígitos en el código postal.
    if (!modoBugs && !/^\d{5}$/.test(cp)) {
      errores.cp = "El código postal debe tener exactamente 5 dígitos numéricos.";
    }

    if (!metodo) {
      errores.metodo = "Selecciona un método de pago simulado.";
    }

    return {
      valido: Object.keys(errores).length === 0,
      errores: errores,
    };
  }

  function formatearMoneda(monto) {
    const valor = Number(monto || 0);
    return "$" + valor.toFixed(2);
  }

  function generarNumeroPedido(fecha) {
    const momento = fecha instanceof Date ? fecha : new Date();
    const anio = momento.getFullYear();
    const bloque = String(Math.floor(100000 + Math.random() * 900000));
    return "PED-" + anio + "-" + bloque;
  }

  return {
    UMBRAL_ENVIO_GRATIS: UMBRAL_ENVIO_GRATIS,
    COSTO_ENVIO_ESTANDAR: COSTO_ENVIO_ESTANDAR,
    CUPONES: CUPONES,
    normalizarTexto: normalizarTexto,
    filtrarProductos: filtrarProductos,
    validarCupon: validarCupon,
    calcularTotales: calcularTotales,
    validarFormularioPago: validarFormularioPago,
    formatearMoneda: formatearMoneda,
    generarNumeroPedido: generarNumeroPedido,
  };
});
