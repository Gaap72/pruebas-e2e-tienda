# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object de la pantalla de confirmación de pedido."""

from playwright.sync_api import Locator, expect

from pruebas.paginas.base import PaginaBase


class PaginaConfirmacion(PaginaBase):
    """Consultas sobre el pedido simulado confirmado."""

    @property
    def vista(self) -> Locator:
        return self.page.get_by_test_id("vista-confirmacion")

    @property
    def numero_pedido(self) -> Locator:
        return self.page.get_by_test_id("numero-pedido")

    @property
    def cliente(self) -> Locator:
        return self.page.get_by_test_id("confirmacion-cliente")

    @property
    def direccion(self) -> Locator:
        return self.page.get_by_test_id("confirmacion-direccion")

    @property
    def metodo(self) -> Locator:
        return self.page.get_by_test_id("confirmacion-metodo")

    @property
    def total(self) -> Locator:
        return self.page.get_by_test_id("confirmacion-total")

    @property
    def articulos(self) -> Locator:
        return self.page.get_by_test_id("confirmacion-articulos")

    @property
    def btn_volver_catalogo(self) -> Locator:
        return self.page.get_by_test_id("volver-catalogo")

    def volver_al_catalogo(self) -> None:
        self.btn_volver_catalogo.click()
        expect(self.titulo_pagina).to_have_text("Catálogo de papelería")
