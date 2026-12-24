# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas E2E del formulario de pago simulado, compra completa y navegación con teclado."""

import re

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import (
    CUPON_VALIDO,
    DATOS_PAGO_VALIDOS,
    PROD_BITACORA,
    PROD_CUADERNO_A5,
)
from pruebas.paginas import PaginaCarrito, PaginaCatalogo, PaginaConfirmacion, PaginaPago


@pytest.mark.regresion
def test_formulario_pago_declara_demo_y_no_pide_tarjeta(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)
    pago = PaginaPago(pagina_con_carrito)

    carrito.continuar_a_pago()
    expect(pago.aviso_demo).to_be_visible()
    expect(pago.aviso_demo).to_contain_text("simulado")
    expect(pago.select_metodo).to_have_value("Pago simulado (sin cobro)")

    # Garantizar que no existe ningún campo de tarjeta bancaria.
    campos_tarjeta = pagina_con_carrito.locator(
        'input[name*="tarjeta" i], input[name*="card" i], input[autocomplete="cc-number"]'
    )
    expect(campos_tarjeta).to_have_count(0)


@pytest.mark.regresion
def test_validaciones_de_cada_campo_del_formulario_pago(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)
    pago = PaginaPago(pagina_con_carrito)
    carrito.continuar_a_pago()

    # Envío completamente vacío: todos los campos obligatorios muestran error.
    pago.enviar()
    expect(pago.error_nombre).to_contain_text("nombre")
    expect(pago.error_correo).to_contain_text("correo")
    expect(pago.error_direccion).to_contain_text("dirección")
    expect(pago.error_cp).to_contain_text("5 dígitos")

    # Correo con formato inválido y código postal de 4 dígitos.
    pago.completar_formulario(
        nombre="Ana Morales",
        correo="correo-sin-arroba",
        direccion="Calle Norte 45",
        cp="1234",
    )
    pago.enviar()
    expect(pago.error_nombre).to_have_text("")
    expect(pago.error_correo).to_contain_text("correo electrónico válido")
    expect(pago.error_direccion).to_have_text("")
    expect(pago.error_cp).to_contain_text("5 dígitos")

    # Código postal con letras también debe rechazarse.
    pago.input_correo.fill("ana@ejemplo.com")
    pago.input_cp.fill("ABCDE")
    pago.enviar()
    expect(pago.error_correo).to_have_text("")
    expect(pago.error_cp).to_contain_text("5 dígitos")


@pytest.mark.humo
def test_compra_completa_camino_feliz(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    carrito = PaginaCarrito(pagina_limpia)
    pago = PaginaPago(pagina_limpia)
    confirmacion = PaginaConfirmacion(pagina_limpia)

    # Dos bitácoras ($250 x 2 = $500 -> envío gratis) + cupón BIENVENIDA10 (-$50) = $450.00
    catalogo.agregar_rapido(PROD_BITACORA)
    catalogo.agregar_rapido(PROD_BITACORA)
    catalogo.ir_a_carrito()

    carrito.aplicar_cupon(CUPON_VALIDO)
    expect(carrito.resumen_total).to_have_text("$450.00")

    carrito.continuar_a_pago()
    expect(pago.resumen_total).to_have_text("$450.00")
    pago.completar_formulario(**DATOS_PAGO_VALIDOS)
    pago.enviar()

    expect(confirmacion.vista).to_be_visible()
    expect(confirmacion.numero_pedido).to_have_text(re.compile(r"^PED-\d{4}-\d{6}$"))
    expect(confirmacion.cliente).to_contain_text("Ana Morales")
    expect(confirmacion.direccion).to_contain_text("06000")
    expect(confirmacion.metodo).to_have_text("Pago simulado (sin cobro)")
    expect(confirmacion.total).to_have_text("$450.00")
    expect(confirmacion.articulos).to_contain_text("Bitácora Tapa Dura × 2")
    expect(confirmacion.contador_carrito).to_have_text("0")

    confirmacion.volver_al_catalogo()
    expect(catalogo.tarjetas_productos).to_have_count(12)


def _tabular_hasta(
    page: Page,
    testid: str,
    *,
    retroceder: bool = False,
    max_pasos: int = 80,
) -> None:
    """Navega únicamente con Tab o Shift+Tab hasta enfocar el elemento indicado."""
    tecla = "Shift+Tab" if retroceder else "Tab"
    for _ in range(max_pasos):
        page.keyboard.press(tecla)
        actual = page.evaluate(
            "() => document.activeElement && document.activeElement.getAttribute('data-testid')"
        )
        if actual == testid:
            return
    raise AssertionError(
        f"No se pudo llegar con {tecla} a data-testid='{testid}' en {max_pasos} pasos."
    )


@pytest.mark.regresion
def test_flujo_de_compra_solo_con_teclado(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    carrito = PaginaCarrito(pagina_limpia)
    pago = PaginaPago(pagina_limpia)
    confirmacion = PaginaConfirmacion(pagina_limpia)

    # Llegar al botón de agregar del primer producto únicamente con Tab y activarlo con Enter.
    _tabular_hasta(pagina_limpia, f"agregar-producto-{PROD_CUADERNO_A5}")
    pagina_limpia.keyboard.press("Enter")
    expect(catalogo.contador_carrito).to_have_text("1")

    # Regresar al botón de navegación del carrito con Shift+Tab y abrirlo con Enter.
    _tabular_hasta(pagina_limpia, "nav-carrito", retroceder=True)
    pagina_limpia.keyboard.press("Enter")
    expect(carrito.vista).to_be_visible()

    # Avanzar con Tab hasta el botón de continuar al pago y activarlo con Space.
    _tabular_hasta(pagina_limpia, "ir-a-pago")
    pagina_limpia.keyboard.press("Space")
    expect(pago.vista).to_be_visible()

    # Llegar al primer campo del formulario con Tab, completar todo con teclado y enviar con Enter.
    _tabular_hasta(pagina_limpia, "pago-nombre")
    pagina_limpia.keyboard.type("Luis Hernández")
    pagina_limpia.keyboard.press("Tab")
    pagina_limpia.keyboard.type("luis@ejemplo.com")
    pagina_limpia.keyboard.press("Tab")
    pagina_limpia.keyboard.type("Calle Sur 88, Col. Jardín")
    pagina_limpia.keyboard.press("Tab")
    pagina_limpia.keyboard.type("44100")
    pagina_limpia.keyboard.press("Tab")  # select método
    pagina_limpia.keyboard.press("Tab")  # botón volver
    pagina_limpia.keyboard.press("Tab")  # botón confirmar
    pagina_limpia.keyboard.press("Enter")

    expect(confirmacion.vista).to_be_visible()
    expect(confirmacion.numero_pedido).to_have_text(re.compile(r"^PED-\d{4}-\d{6}$"))
