# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object del catálogo de productos."""

from playwright.sync_api import Locator, expect

from pruebas.paginas.base import PaginaBase

MAPA_CATEGORIAS = {
    "Todas": "categoria-todas",
    "Cuadernos": "categoria-cuadernos",
    "Escritura": "categoria-escritura",
    "Organización": "categoria-organizacion",
    "Papel y notas": "categoria-papel-y-notas",
}


class PaginaCatalogo(PaginaBase):
    """Acciones y consultas sobre el catálogo, búsqueda y filtros."""

    @property
    def buscador(self) -> Locator:
        return self.page.get_by_test_id("buscador-input")

    @property
    def grid_productos(self) -> Locator:
        return self.page.get_by_test_id("grid-productos")

    @property
    def tarjetas_productos(self) -> Locator:
        return self.grid_productos.locator("article.tarjeta-producto")

    @property
    def catalogo_vacio(self) -> Locator:
        return self.page.get_by_test_id("catalogo-vacio")

    @property
    def catalogo_error(self) -> Locator:
        return self.page.get_by_test_id("catalogo-error")

    @property
    def btn_reintentar_catalogo(self) -> Locator:
        return self.page.get_by_test_id("reintentar-catalogo")

    @property
    def btn_limpiar_filtros(self) -> Locator:
        return self.page.get_by_test_id("limpiar-filtros")

    @property
    def contador_resultados(self) -> Locator:
        return self.page.get_by_test_id("contador-resultados")

    def buscar(self, texto: str) -> None:
        self.buscador.fill(texto)

    def seleccionar_categoria(self, categoria: str) -> None:
        testid = MAPA_CATEGORIAS[categoria]
        boton = self.page.get_by_test_id(testid)
        boton.click()
        expect(boton).to_have_attribute("aria-pressed", "true")

    def limpiar_filtros(self) -> None:
        self.btn_limpiar_filtros.click()

    def tarjeta_de(self, id_producto: str) -> Locator:
        return self.page.get_by_test_id(f"tarjeta-producto-{id_producto}")

    def agregar_rapido(self, id_producto: str) -> None:
        self.page.get_by_test_id(f"agregar-producto-{id_producto}").click()

    def abrir_detalle(self, id_producto: str) -> None:
        self.page.get_by_test_id(f"ver-detalle-{id_producto}").click()
        expect(self.page.get_by_test_id("detalle-producto")).to_be_visible()
