# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas E2E del inicio y cierre de sesión de prueba."""

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import (
    DATOS_PAGO_VALIDOS,
    PROD_ESTUCHE,
    USUARIO_DEMO_CONTRASENA,
    USUARIO_DEMO_CORREO,
    USUARIO_DEMO_NOMBRE,
)
from pruebas.paginas import (
    PaginaCarrito,
    PaginaCatalogo,
    PaginaConfirmacion,
    PaginaPago,
    PaginaSesion,
)


@pytest.mark.humo
def test_inicio_sesion_correcto_persiste_y_cierra(pagina_limpia: Page) -> None:
    sesion = PaginaSesion(pagina_limpia)
    sesion.ir_a_sesion()

    expect(sesion.aviso_demo).to_contain_text(USUARIO_DEMO_CORREO)
    sesion.iniciar_sesion(USUARIO_DEMO_CORREO, USUARIO_DEMO_CONTRASENA)

    expect(sesion.usuario_activo).to_contain_text(USUARIO_DEMO_NOMBRE)
    expect(sesion.nav_sesion).to_contain_text("activa")

    # Verificar persistencia tras recargar el navegador.
    pagina_limpia.reload(wait_until="domcontentloaded")
    sesion.esperar_app_lista()
    sesion.ir_a_sesion()
    expect(sesion.usuario_activo).to_contain_text(USUARIO_DEMO_CORREO)

    # Cerrar sesión.
    sesion.cerrar_sesion()
    expect(sesion.formulario).to_be_visible()
    expect(sesion.nav_sesion).to_have_text("Mi cuenta")


@pytest.mark.regresion
@pytest.mark.parametrize(
    ("correo", "contrasena"),
    [
        (USUARIO_DEMO_CORREO, "clave-incorrecta"),
        ("nadie@ejemplo.com", USUARIO_DEMO_CONTRASENA),
        ("", ""),
    ],
)
def test_inicio_sesion_incorrecto_muestra_error(
    pagina_limpia: Page,
    correo: str,
    contrasena: str,
) -> None:
    sesion = PaginaSesion(pagina_limpia)
    sesion.ir_a_sesion()
    sesion.iniciar_sesion(correo, contrasena)

    expect(sesion.mensaje_error).to_contain_text("Credenciales incorrectas")
    expect(sesion.usuario_activo).to_be_hidden()


@pytest.mark.regresion
def test_usuario_con_sesion_ve_su_pedido_en_historial(pagina_con_sesion: Page) -> None:
    catalogo = PaginaCatalogo(pagina_con_sesion)
    carrito = PaginaCarrito(pagina_con_sesion)
    pago = PaginaPago(pagina_con_sesion)
    confirmacion = PaginaConfirmacion(pagina_con_sesion)
    sesion = PaginaSesion(pagina_con_sesion)

    catalogo.agregar_rapido(PROD_ESTUCHE)
    catalogo.ir_a_carrito()
    carrito.continuar_a_pago()
    pago.completar_formulario(**DATOS_PAGO_VALIDOS)
    pago.enviar()

    expect(confirmacion.vista).to_be_visible()
    numero = confirmacion.numero_pedido.inner_text()

    sesion.ir_a_sesion()
    expect(sesion.historial_pedidos).to_contain_text(numero)
