# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas del modo con errores (?bugs=1).

No se ejecutan por defecto; correr con:
    python -B -m pytest -q -p no:cacheprovider -m bugs

Cada prueba usa xfail(strict=True, raises=AssertionError):
- Primero verifica el valor erróneo exacto producido por el bug (cualquier fallo aquí lanza
  RuntimeError y cuenta como error real, nunca como XFAIL).
- Después comprueba el comportamiento correcto esperado; si el bug está presente falla con
  AssertionError y pytest reporta XFAIL.
- Si el bug desaparece de la tienda, falla la verificación previa (FAILED); si no hay navegador,
  la prueba termina en ERROR. En ningún caso se cuenta como bug detectado.
"""

import re
from collections.abc import Callable

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import (
    CUPON_VALIDO,
    PROD_BITACORA,
    PROD_CUADERNO_A5,
)
from pruebas.paginas import PaginaCarrito, PaginaCatalogo, PaginaConfirmacion, PaginaPago


def _exigir_precondicion(accion: Callable[[], None], descripcion: str) -> None:
    """Ejecuta pasos previos y verifica el valor erróneo exacto del bug.

    Convierte cualquier AssertionError inesperado en RuntimeError para que
    xfail(raises=AssertionError) solo acepte el fallo de la aserción final.
    """
    try:
        accion()
    except AssertionError as exc:
        raise RuntimeError(f"Precondición de bug no cumplida ({descripcion}): {exc}") from exc


@pytest.mark.bugs
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Bug #1 (?bugs=1): el cupón BIENVENIDA10 se aplica dos veces (20 % en lugar de 10 %).",
)
def test_bug_cupon_aplicado_dos_veces(pagina_con_bugs: Page) -> None:
    catalogo = PaginaCatalogo(pagina_con_bugs)
    carrito = PaginaCarrito(pagina_con_bugs)

    def preparar_y_verificar_bug() -> None:
        # Cuaderno A5 ($190): en ?bugs=1 el cupón calcula -$38.00 (20 %) en vez de -$19.00 (10 %).
        catalogo.agregar_rapido(PROD_CUADERNO_A5)
        catalogo.ir_a_carrito()
        carrito.aplicar_cupon(CUPON_VALIDO)
        expect(carrito.resumen_descuento).to_have_text("-$38.00")

    _exigir_precondicion(preparar_y_verificar_bug, "descuento doble -$38.00")

    expect(carrito.resumen_descuento).to_have_text("-$19.00", timeout=1500)


@pytest.mark.bugs
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Bug #2 (?bugs=1): el envío gratis exige > $500 en lugar de >= $500.",
)
def test_bug_envio_gratis_falla_en_limite_exacto(pagina_con_bugs: Page) -> None:
    catalogo = PaginaCatalogo(pagina_con_bugs)
    carrito = PaginaCarrito(pagina_con_bugs)

    def preparar_y_verificar_bug() -> None:
        # Dos bitácoras = $500.00 exactos -> en ?bugs=1 cobra $75.00 en vez de envío gratis.
        catalogo.agregar_rapido(PROD_BITACORA)
        catalogo.agregar_rapido(PROD_BITACORA)
        catalogo.ir_a_carrito()
        expect(carrito.resumen_subtotal).to_have_text("$500.00")
        expect(carrito.resumen_envio).to_have_text("$75.00")

    _exigir_precondicion(preparar_y_verificar_bug, "envío cobrado de $75.00 en $500.00 exactos")

    expect(carrito.resumen_envio).to_have_text("$0.00 (Gratis)", timeout=1500)


@pytest.mark.bugs
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Bug #3 (?bugs=1): se omite la validación de 5 dígitos en el código postal.",
)
def test_bug_codigo_postal_invalido_no_se_rechaza(pagina_con_bugs: Page) -> None:
    catalogo = PaginaCatalogo(pagina_con_bugs)
    carrito = PaginaCarrito(pagina_con_bugs)
    pago = PaginaPago(pagina_con_bugs)
    confirmacion = PaginaConfirmacion(pagina_con_bugs)

    def preparar_y_verificar_bug() -> None:
        catalogo.agregar_rapido(PROD_CUADERNO_A5)
        catalogo.ir_a_carrito()
        carrito.continuar_a_pago()
        pago.completar_formulario(
            nombre="Ana Morales",
            correo="ana@ejemplo.com",
            direccion="Calle Central 100",
            cp="123",
        )
        pago.enviar()
        # En ?bugs=1 permite confirmar el pedido pese al código postal inválido.
        expect(confirmacion.vista).to_be_visible()
        expect(confirmacion.numero_pedido).to_have_text(re.compile(r"^PED-\d{4}-\d{6}$"))

    _exigir_precondicion(preparar_y_verificar_bug, "pedido confirmado con código postal inválido")

    expect(pago.error_cp).to_contain_text("5 dígitos", timeout=1500)
