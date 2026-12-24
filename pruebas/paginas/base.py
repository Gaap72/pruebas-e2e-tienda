# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Clase base para todos los Page Objects de la tienda."""

from playwright.sync_api import Locator, Page, expect


class PaginaBase:
    """Encapsula la navegación común y los elementos del encabezado."""

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def titulo_pagina(self) -> Locator:
        return self.page.get_by_test_id("titulo-pagina")

    @property
    def nav_catalogo(self) -> Locator:
        return self.page.get_by_test_id("nav-catalogo")

    @property
    def nav_carrito(self) -> Locator:
        return self.page.get_by_test_id("nav-carrito")

    @property
    def contador_carrito(self) -> Locator:
        return self.page.get_by_test_id("contador-carrito")

    @property
    def nav_sesion(self) -> Locator:
        return self.page.get_by_test_id("nav-sesion")

    @property
    def indicador_bugs(self) -> Locator:
        return self.page.get_by_test_id("indicador-bugs")

    @property
    def mensaje_estado(self) -> Locator:
        return self.page.get_by_test_id("mensaje-estado")

    def esperar_app_lista(self) -> None:
        expect(self.page.locator('body[data-app-lista="true"]')).to_be_visible()

    def ir_a_catalogo(self) -> None:
        self.nav_catalogo.click()
        expect(self.titulo_pagina).to_have_text("Catálogo de papelería")

    def ir_a_carrito(self) -> None:
        self.nav_carrito.click()
        expect(self.page.get_by_test_id("vista-carrito")).to_be_visible()

    def ir_a_sesion(self) -> None:
        self.nav_sesion.click()
        expect(self.page.get_by_test_id("vista-sesion")).to_be_visible()
