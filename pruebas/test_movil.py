# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas E2E responsive en emulación móvil (Pixel 7)."""

import re

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import DATOS_PAGO_VALIDOS, PROD_CUADERNO_A5
from pruebas.paginas import (
    PaginaCarrito,
    PaginaCatalogo,
    PaginaConfirmacion,
    PaginaPago,
    PaginaSesion,
)


def _sin_desbordamiento_horizontal(page: Page) -> None:
    medidas = page.evaluate(
        "() => ({ scrollWidth: document.documentElement.scrollWidth, "
        "clientWidth: document.documentElement.clientWidth })"
    )
    assert medidas["scrollWidth"] <= medidas["clientWidth"], (
        f"Desbordamiento horizontal detectado en móvil: {medidas}"
    )


@pytest.mark.movil
def test_diseno_responsive_sin_desbordamiento_en_movil(pagina_movil: Page) -> None:
    catalogo = PaginaCatalogo(pagina_movil)
    carrito = PaginaCarrito(pagina_movil)
    sesion = PaginaSesion(pagina_movil)

    _sin_desbordamiento_horizontal(pagina_movil)

    catalogo.agregar_rapido(PROD_CUADERNO_A5)
    catalogo.ir_a_carrito()
    _sin_desbordamiento_horizontal(pagina_movil)

    carrito.continuar_a_pago()
    _sin_desbordamiento_horizontal(pagina_movil)

    sesion.ir_a_sesion()
    _sin_desbordamiento_horizontal(pagina_movil)


@pytest.mark.movil
def test_comprobacion_movil_detecta_desbordamiento_real(pagina_movil: Page) -> None:
    """Asegura que el CSS no oculte un desbordamiento horizontal real con overflow-x: hidden."""
    pagina_movil.evaluate(
        """() => {
            const bloque = document.createElement('div');
            bloque.id = 'prueba-desbordamiento';
            bloque.style.width = '3000px';
            bloque.style.height = '10px';
            document.body.appendChild(bloque);
        }"""
    )
    with pytest.raises(AssertionError, match="Desbordamiento horizontal"):
        _sin_desbordamiento_horizontal(pagina_movil)


@pytest.mark.movil
def test_flujo_completo_de_compra_en_movil(pagina_movil: Page) -> None:
    catalogo = PaginaCatalogo(pagina_movil)
    carrito = PaginaCarrito(pagina_movil)
    pago = PaginaPago(pagina_movil)
    confirmacion = PaginaConfirmacion(pagina_movil)

    catalogo.buscar("cuaderno")
    expect(catalogo.tarjeta_de(PROD_CUADERNO_A5)).to_be_visible()
    catalogo.agregar_rapido(PROD_CUADERNO_A5)
    expect(catalogo.contador_carrito).to_have_text("1")

    catalogo.ir_a_carrito()
    carrito.continuar_a_pago()
    pago.completar_formulario(**DATOS_PAGO_VALIDOS)
    pago.enviar()

    expect(confirmacion.vista).to_be_visible()
    expect(confirmacion.numero_pedido).to_have_text(re.compile(r"^PED-\d{4}-\d{6}$"))
    _sin_desbordamiento_horizontal(pagina_movil)
