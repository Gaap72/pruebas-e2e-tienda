# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object del inicio y cierre de sesión de prueba."""

from playwright.sync_api import Locator

from pruebas.paginas.base import PaginaBase


class PaginaSesion(PaginaBase):
    """Acciones de autenticación de usuario ficticio."""

    @property
    def vista(self) -> Locator:
        return self.page.get_by_test_id("vista-sesion")

    @property
    def aviso_demo(self) -> Locator:
        return self.page.get_by_test_id("aviso-sesion-demo")

    @property
    def formulario(self) -> Locator:
        return self.page.get_by_test_id("form-sesion")

    @property
    def input_correo(self) -> Locator:
        return self.page.get_by_test_id("sesion-correo")

    @property
    def input_contrasena(self) -> Locator:
        return self.page.get_by_test_id("sesion-contrasena")

    @property
    def btn_enviar(self) -> Locator:
        return self.page.get_by_test_id("sesion-enviar")

    @property
    def mensaje_error(self) -> Locator:
        return self.page.get_by_test_id("sesion-error")

    @property
    def usuario_activo(self) -> Locator:
        return self.page.get_by_test_id("usuario-activo")

    @property
    def btn_cerrar_sesion(self) -> Locator:
        return self.page.get_by_test_id("sesion-cerrar")

    @property
    def historial_pedidos(self) -> Locator:
        return self.page.get_by_test_id("historial-pedidos")

    def iniciar_sesion(self, correo: str, contrasena: str) -> None:
        self.input_correo.fill(correo)
        self.input_contrasena.fill(contrasena)
        self.btn_enviar.click()

    def cerrar_sesion(self) -> None:
        self.btn_cerrar_sesion.click()
