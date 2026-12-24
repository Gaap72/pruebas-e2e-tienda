# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object del formulario de pago simulado."""

from playwright.sync_api import Locator

from pruebas.paginas.base import PaginaBase


class PaginaPago(PaginaBase):
    """Acciones y validaciones sobre el formulario de pago ficticio."""

    @property
    def vista(self) -> Locator:
        return self.page.get_by_test_id("vista-pago")

    @property
    def aviso_demo(self) -> Locator:
        return self.page.get_by_test_id("aviso-pago-demo")

    @property
    def formulario(self) -> Locator:
        return self.page.get_by_test_id("form-pago")

    @property
    def input_nombre(self) -> Locator:
        return self.page.get_by_test_id("pago-nombre")

    @property
    def input_correo(self) -> Locator:
        return self.page.get_by_test_id("pago-correo")

    @property
    def input_direccion(self) -> Locator:
        return self.page.get_by_test_id("pago-direccion")

    @property
    def input_cp(self) -> Locator:
        return self.page.get_by_test_id("pago-cp")

    @property
    def select_metodo(self) -> Locator:
        return self.page.get_by_test_id("pago-metodo")

    @property
    def error_nombre(self) -> Locator:
        return self.page.get_by_test_id("error-pago-nombre")

    @property
    def error_correo(self) -> Locator:
        return self.page.get_by_test_id("error-pago-correo")

    @property
    def error_direccion(self) -> Locator:
        return self.page.get_by_test_id("error-pago-direccion")

    @property
    def error_cp(self) -> Locator:
        return self.page.get_by_test_id("error-pago-cp")

    @property
    def resumen_total(self) -> Locator:
        return self.page.get_by_test_id("pago-resumen-total")

    @property
    def btn_volver_carrito(self) -> Locator:
        return self.page.get_by_test_id("volver-carrito")

    @property
    def btn_confirmar(self) -> Locator:
        return self.page.get_by_test_id("confirmar-pedido")

    def completar_formulario(
        self,
        *,
        nombre: str = "",
        correo: str = "",
        direccion: str = "",
        cp: str = "",
        metodo: str | None = None,
    ) -> None:
        self.input_nombre.fill(nombre)
        self.input_correo.fill(correo)
        self.input_direccion.fill(direccion)
        self.input_cp.fill(cp)
        if metodo is not None:
            self.select_metodo.select_option(label=metodo)

    def enviar(self) -> None:
        self.btn_confirmar.click()
