# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas E2E del catálogo: búsqueda, filtros por categoría y detalle de producto."""

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import PROD_CUADERNO_A5, PROD_PLUMA_GEL
from pruebas.paginas import PaginaCatalogo, PaginaProducto


@pytest.mark.humo
def test_catalogo_muestra_doce_productos_iniciales(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    expect(catalogo.tarjetas_productos).to_have_count(12)
    expect(catalogo.contador_resultados).to_have_text("Mostrando 12 de 12 productos.")


@pytest.mark.regresion
def test_busqueda_por_palabra_clave_y_sin_acentos(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)

    catalogo.buscar("bambu")
    expect(catalogo.tarjetas_productos).to_have_count(1)
    expect(catalogo.grid_productos).to_contain_text("Organizador de Escritorio")

    catalogo.buscar("PLUMA")
    expect(catalogo.tarjeta_de(PROD_PLUMA_GEL)).to_be_visible()


@pytest.mark.regresion
def test_busqueda_sin_resultados_y_restablecer_filtros(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)

    catalogo.buscar("articulo-inexistente-xyz")
    expect(catalogo.tarjetas_productos).to_have_count(0)
    expect(catalogo.catalogo_vacio).to_be_visible()

    catalogo.limpiar_filtros()
    expect(catalogo.catalogo_vacio).to_be_hidden()
    expect(catalogo.tarjetas_productos).to_have_count(12)


@pytest.mark.regresion
@pytest.mark.parametrize(
    ("categoria", "esperados"),
    [
        ("Cuadernos", 3),
        ("Escritura", 3),
        ("Organización", 3),
        ("Papel y notas", 3),
    ],
)
def test_filtro_por_categoria(pagina_limpia: Page, categoria: str, esperados: int) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    catalogo.seleccionar_categoria(categoria)
    expect(catalogo.tarjetas_productos).to_have_count(esperados)
    expect(catalogo.contador_resultados).to_have_text(
        f"Mostrando {esperados} de 12 productos."
    )


@pytest.mark.regresion
def test_filtro_combinado_categoria_y_busqueda(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    catalogo.seleccionar_categoria("Cuadernos")
    catalogo.buscar("kraft")
    expect(catalogo.tarjetas_productos).to_have_count(1)
    expect(catalogo.grid_productos).to_contain_text("Libreta Kraft de Bolsillo")


@pytest.mark.humo
def test_detalle_de_producto_y_agregar_varias_unidades(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    detalle = PaginaProducto(pagina_limpia)

    catalogo.abrir_detalle(PROD_CUADERNO_A5)
    expect(detalle.titulo).to_have_text("Cuaderno Punteado A5")
    expect(detalle.categoria).to_have_text("Cuadernos")
    expect(detalle.precio).to_have_text("$190.00")
    expect(detalle.sku).to_contain_text("TP-001")

    detalle.agregar_con_cantidad(3)
    expect(catalogo.contador_carrito).to_have_text("3")
    expect(catalogo.mensaje_estado).to_contain_text("Cuaderno Punteado A5")


@pytest.mark.regresion
def test_cada_producto_renderiza_ilustracion_propia(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    expect(catalogo.tarjetas_productos).to_have_count(12)

    fuentes = catalogo.grid_productos.locator("img").evaluate_all(
        "(imgs) => imgs.map((img) => img.getAttribute('src') || '')"
    )
    assert len(fuentes) == 12
    assert all(src.startswith("data:image/svg+xml") for src in fuentes)
    assert len(set(fuentes)) == 12


@pytest.mark.regresion
def test_datos_corruptos_en_localstorage_no_impiden_arranque(pagina_limpia: Page) -> None:
    errores_pagina: list[str] = []
    pagina_limpia.on("pageerror", lambda err: errores_pagina.append(str(err)))

    pagina_limpia.evaluate(
        """() => {
            window.localStorage.setItem('tinta_papel_carrito', '{}');
            window.localStorage.setItem('tinta_papel_cupon', '12345');
            window.localStorage.setItem('tinta_papel_sesion', '[]');
            window.localStorage.setItem('tinta_papel_pedidos', '{"roto": true}');
        }"""
    )
    pagina_limpia.reload(wait_until="domcontentloaded")

    catalogo = PaginaCatalogo(pagina_limpia)
    catalogo.esperar_app_lista()
    expect(catalogo.tarjetas_productos).to_have_count(12)
    expect(catalogo.contador_carrito).to_have_text("0")

    catalogo.ir_a_carrito()
    expect(pagina_limpia.get_by_test_id("carrito-vacio")).to_be_visible()
    catalogo.ir_a_sesion()
    expect(pagina_limpia.get_by_test_id("form-sesion")).to_be_visible()
    assert errores_pagina == []


@pytest.mark.regresion
def test_catalogo_muestra_error_si_falla_carga_y_permite_reintentar(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)

    pagina_limpia.route(
        "**/datos/productos.json",
        lambda ruta: ruta.fulfill(status=500, content_type="text/plain", body="Error interno"),
    )
    pagina_limpia.reload(wait_until="domcontentloaded")
    catalogo.esperar_app_lista()

    expect(catalogo.catalogo_error).to_be_visible()
    expect(catalogo.catalogo_vacio).to_be_hidden()
    expect(catalogo.tarjetas_productos).to_have_count(0)

    pagina_limpia.unroute("**/datos/productos.json")
    catalogo.btn_reintentar_catalogo.click()

    expect(catalogo.catalogo_error).to_be_hidden()
    expect(catalogo.tarjetas_productos).to_have_count(12)
