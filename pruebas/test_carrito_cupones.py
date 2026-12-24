# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas E2E de carrito, persistencia en localStorage, cupones y envío gratis."""

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import (
    CUPON_CADUCADO,
    CUPON_INVALIDO,
    CUPON_VALIDO,
    PROD_BITACORA,
    PROD_CUADERNO_A5,
    PROD_ESTUCHE,
    PROD_LIBRETA_KRAFT,
    PROD_ORGANIZADOR,
    PROD_PLANIFICADOR,
)
from pruebas.paginas import PaginaCarrito, PaginaCatalogo, PaginaProducto


@pytest.mark.humo
def test_gestion_cantidades_y_eliminacion_en_carrito(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)

    expect(carrito.cantidad_de(PROD_CUADERNO_A5)).to_have_text("1")
    carrito.aumentar(PROD_CUADERNO_A5)
    expect(carrito.cantidad_de(PROD_CUADERNO_A5)).to_have_text("2")
    # 2 x 190 + 150 = 530 -> envío gratis
    expect(carrito.resumen_subtotal).to_have_text("$530.00")
    expect(carrito.resumen_envio).to_have_text("$0.00 (Gratis)")
    expect(carrito.resumen_total).to_have_text("$530.00")

    carrito.disminuir(PROD_CUADERNO_A5)
    expect(carrito.cantidad_de(PROD_CUADERNO_A5)).to_have_text("1")
    expect(carrito.resumen_subtotal).to_have_text("$340.00")

    carrito.eliminar(PROD_ESTUCHE)
    expect(carrito.item(PROD_ESTUCHE)).to_have_count(0)
    expect(carrito.contador_carrito).to_have_text("1")
    expect(carrito.resumen_subtotal).to_have_text("$190.00")


@pytest.mark.regresion
def test_carrito_y_cupon_persisten_al_recargar(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)
    carrito.aplicar_cupon(CUPON_VALIDO)
    expect(carrito.resumen_descuento).to_have_text("-$34.00")

    pagina_con_carrito.reload(wait_until="domcontentloaded")
    carrito.esperar_app_lista()
    expect(carrito.contador_carrito).to_have_text("2")

    carrito.ir_a_carrito()
    expect(carrito.item(PROD_CUADERNO_A5)).to_be_visible()
    expect(carrito.item(PROD_ESTUCHE)).to_be_visible()
    expect(carrito.resumen_subtotal).to_have_text("$340.00")
    expect(carrito.resumen_descuento).to_have_text("-$34.00")
    expect(carrito.resumen_envio).to_have_text("$75.00")
    expect(carrito.resumen_total).to_have_text("$381.00")


@pytest.mark.regresion
@pytest.mark.parametrize("entrada_cupon", [CUPON_VALIDO, "  bienvenida10  ", "Bienvenida10"])
def test_cupon_valido_normaliza_mayusculas_y_espacios(
    pagina_con_carrito: Page,
    entrada_cupon: str,
) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)
    carrito.aplicar_cupon(entrada_cupon)

    expect(carrito.mensaje_cupon).to_contain_text("BIENVENIDA10")
    expect(carrito.resumen_descuento).to_have_text("-$34.00")
    # 340 - 34 + 75 envío = 381
    expect(carrito.resumen_total).to_have_text("$381.00")

    carrito.quitar_cupon()
    expect(carrito.resumen_descuento).to_have_text("-$0.00")
    expect(carrito.resumen_total).to_have_text("$415.00")


@pytest.mark.regresion
def test_cupon_caducado_e_invalido_muestran_error(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)

    carrito.aplicar_cupon(CUPON_CADUCADO)
    expect(carrito.mensaje_cupon).to_contain_text("ha caducado")
    expect(carrito.resumen_descuento).to_have_text("-$0.00")

    carrito.aplicar_cupon(CUPON_INVALIDO)
    expect(carrito.mensaje_cupon).to_contain_text("no es válido")
    expect(carrito.resumen_descuento).to_have_text("-$0.00")


@pytest.mark.humo
def test_envio_gratis_en_el_limite_exacto_de_500(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    carrito = PaginaCarrito(pagina_limpia)

    # 250 + 150 + 95 = $495 (por debajo del umbral de $500 -> envío $75)
    catalogo.agregar_rapido(PROD_BITACORA)
    catalogo.agregar_rapido(PROD_ESTUCHE)
    catalogo.agregar_rapido(PROD_LIBRETA_KRAFT)
    catalogo.ir_a_carrito()

    expect(carrito.resumen_subtotal).to_have_text("$495.00")
    expect(carrito.resumen_envio).to_have_text("$75.00")
    expect(carrito.aviso_envio).to_contain_text("$5.00")

    # Sustituir libreta ($95) por planificador ($100): 250 + 150 + 100 = $500 exactos -> envío $0
    carrito.eliminar(PROD_LIBRETA_KRAFT)
    carrito.ir_a_catalogo()
    catalogo.agregar_rapido(PROD_PLANIFICADOR)
    catalogo.ir_a_carrito()

    expect(carrito.resumen_subtotal).to_have_text("$500.00")
    expect(carrito.resumen_envio).to_have_text("$0.00 (Gratis)")
    expect(carrito.aviso_envio).to_contain_text("envío gratis")
    expect(carrito.resumen_total).to_have_text("$500.00")


@pytest.mark.regresion
def test_vaciar_carrito_limpia_mensaje_y_campo_de_cupon(pagina_con_carrito: Page) -> None:
    catalogo = PaginaCatalogo(pagina_con_carrito)
    carrito = PaginaCarrito(pagina_con_carrito)

    # Aplicar cupón y vaciar completamente el carrito usando eliminar y disminuir.
    carrito.aplicar_cupon(CUPON_VALIDO)
    expect(carrito.mensaje_cupon).to_contain_text("BIENVENIDA10")
    expect(carrito.resumen_descuento).to_have_text("-$34.00")

    carrito.eliminar(PROD_ESTUCHE)
    carrito.disminuir(PROD_CUADERNO_A5)
    expect(carrito.carrito_vacio).to_be_visible()

    # Al volver a agregar un producto no debe quedar mensaje ni cupón fantasma.
    carrito.btn_ir_catalogo.click()
    catalogo.agregar_rapido(PROD_PLANIFICADOR)
    catalogo.ir_a_carrito()

    expect(carrito.input_cupon).to_have_value("")
    expect(carrito.mensaje_cupon).to_have_text("")
    expect(carrito.btn_quitar_cupon).to_be_hidden()
    expect(carrito.resumen_descuento).to_have_text("-$0.00")


@pytest.mark.regresion
def test_cupon_invalido_o_caducado_tras_valido_elimina_descuento(pagina_con_carrito: Page) -> None:
    carrito = PaginaCarrito(pagina_con_carrito)

    carrito.aplicar_cupon(CUPON_VALIDO)
    expect(carrito.resumen_descuento).to_have_text("-$34.00")
    expect(carrito.btn_quitar_cupon).to_be_visible()

    # Un cupón inválido posterior debe anular el descuento para que mensaje y total coincidan.
    carrito.aplicar_cupon(CUPON_INVALIDO)
    expect(carrito.mensaje_cupon).to_contain_text("no es válido")
    expect(carrito.resumen_descuento).to_have_text("-$0.00")
    expect(carrito.resumen_total).to_have_text("$415.00")
    expect(carrito.btn_quitar_cupon).to_be_hidden()

    # Lo mismo al aplicar uno caducado tras uno válido.
    carrito.aplicar_cupon(CUPON_VALIDO)
    expect(carrito.resumen_descuento).to_have_text("-$34.00")
    carrito.aplicar_cupon(CUPON_CADUCADO)
    expect(carrito.mensaje_cupon).to_contain_text("ha caducado")
    expect(carrito.resumen_descuento).to_have_text("-$0.00")
    expect(carrito.btn_quitar_cupon).to_be_hidden()


@pytest.mark.regresion
def test_cantidades_exigen_enteros_y_respetan_stock(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    detalle = PaginaProducto(pagina_limpia)
    carrito = PaginaCarrito(pagina_limpia)

    # Organizador de Escritorio tiene 14 unidades en stock.
    catalogo.abrir_detalle(PROD_ORGANIZADOR)

    # Rechaza cantidades decimales (1.5 y 21.5).
    detalle.input_cantidad.fill("1.5")
    detalle.btn_agregar.click()
    expect(detalle.modal).to_be_visible()
    expect(detalle.error_cantidad).to_contain_text("cantidad entera")
    expect(catalogo.contador_carrito).to_have_text("0")

    detalle.input_cantidad.fill("21.5")
    detalle.btn_agregar.click()
    expect(detalle.modal).to_be_visible()
    expect(detalle.error_cantidad).to_contain_text("cantidad entera")

    # Rechaza cantidad entera superior al stock disponible (15 > 14).
    detalle.input_cantidad.fill("15")
    detalle.btn_agregar.click()
    expect(detalle.modal).to_be_visible()
    expect(detalle.error_cantidad).to_contain_text("14")
    expect(catalogo.contador_carrito).to_have_text("0")

    # Permite agregar exactamente el stock disponible (14) y bloquea superar ese límite.
    detalle.agregar_con_cantidad(14)
    expect(catalogo.contador_carrito).to_have_text("14")

    # Intentar agregar una unidad extra desde el catálogo no supera 14.
    catalogo.agregar_rapido(PROD_ORGANIZADOR)
    expect(catalogo.contador_carrito).to_have_text("14")
    expect(catalogo.mensaje_estado).to_contain_text("14")

    # En el carrito el botón de aumentar queda deshabilitado al alcanzar el stock máximo.
    catalogo.ir_a_carrito()
    expect(carrito.cantidad_de(PROD_ORGANIZADOR)).to_have_text("14")
    expect(pagina_limpia.get_by_test_id(f"aumentar-{PROD_ORGANIZADOR}")).to_be_disabled()
