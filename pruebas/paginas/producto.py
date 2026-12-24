# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object del modal de detalle de producto."""

from playwright.sync_api import Locator, expect

from pruebas.paginas.base import PaginaBase


class PaginaProducto(PaginaBase):
    """Interacciones con la vista detallada de un producto."""

    @property
    def modal(self) -> Locator:
        return self.page.get_by_test_id("detalle-producto")

    @property
    def titulo(self) -> Locator:
        return self.page.get_by_test_id("detalle-titulo")

    @property
    def categoria(self) -> Locator:
        return self.page.get_by_test_id("detalle-categoria")

    @property
    def sku(self) -> Locator:
        return self.page.get_by_test_id("detalle-sku")

    @property
    def precio(self) -> Locator:
        return self.page.get_by_test_id("detalle-precio")

    @property
    def descripcion(self) -> Locator:
        return self.page.get_by_test_id("detalle-descripcion")

    @property
    def imagen(self) -> Locator:
        return self.page.get_by_test_id("detalle-imagen")

    @property
    def input_cantidad(self) -> Locator:
        return self.page.get_by_test_id("detalle-cantidad")

    @property
    def error_cantidad(self) -> Locator:
        return self.page.get_by_test_id("detalle-error")

    @property
    def btn_agregar(self) -> Locator:
        return self.page.get_by_test_id("detalle-agregar")

    @property
    def btn_cerrar(self) -> Locator:
        return self.page.get_by_test_id("detalle-cerrar")

    def agregar_con_cantidad(self, cantidad: int) -> None:
        self.input_cantidad.fill(str(cantidad))
        self.btn_agregar.click()
        expect(self.modal).to_be_hidden()

    def cerrar(self) -> None:
        self.btn_cerrar.click()
        expect(self.modal).to_be_hidden()
