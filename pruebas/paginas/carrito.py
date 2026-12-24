# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Object del carrito de compras y cupones."""

from playwright.sync_api import Locator, expect

from pruebas.paginas.base import PaginaBase


class PaginaCarrito(PaginaBase):
    """Acciones y validaciones sobre el carrito, cupones y totales."""

    @property
    def vista(self) -> Locator:
        return self.page.get_by_test_id("vista-carrito")

    @property
    def carrito_vacio(self) -> Locator:
        return self.page.get_by_test_id("carrito-vacio")

    @property
    def btn_ir_catalogo(self) -> Locator:
        return self.page.get_by_test_id("carrito-ir-catalogo")

    @property
    def lista_items(self) -> Locator:
        return self.page.get_by_test_id("lista-carrito")

    @property
    def input_cupon(self) -> Locator:
        return self.page.get_by_test_id("cupon-input")

    @property
    def btn_aplicar_cupon(self) -> Locator:
        return self.page.get_by_test_id("aplicar-cupon")

    @property
    def btn_quitar_cupon(self) -> Locator:
        return self.page.get_by_test_id("quitar-cupon")

    @property
    def mensaje_cupon(self) -> Locator:
        return self.page.get_by_test_id("cupon-mensaje")

    @property
    def aviso_envio(self) -> Locator:
        return self.page.get_by_test_id("aviso-envio")

    @property
    def resumen_subtotal(self) -> Locator:
        return self.page.get_by_test_id("resumen-subtotal")

    @property
    def resumen_descuento(self) -> Locator:
        return self.page.get_by_test_id("resumen-descuento")

    @property
    def resumen_envio(self) -> Locator:
        return self.page.get_by_test_id("resumen-envio")

    @property
    def resumen_total(self) -> Locator:
        return self.page.get_by_test_id("resumen-total")

    @property
    def btn_ir_a_pago(self) -> Locator:
        return self.page.get_by_test_id("ir-a-pago")

    def item(self, id_producto: str) -> Locator:
        return self.page.get_by_test_id(f"item-carrito-{id_producto}")

    def cantidad_de(self, id_producto: str) -> Locator:
        return self.page.get_by_test_id(f"cantidad-{id_producto}")

    def aumentar(self, id_producto: str) -> None:
        self.page.get_by_test_id(f"aumentar-{id_producto}").click()

    def disminuir(self, id_producto: str) -> None:
        self.page.get_by_test_id(f"disminuir-{id_producto}").click()

    def eliminar(self, id_producto: str) -> None:
        self.page.get_by_test_id(f"eliminar-{id_producto}").click()

    def aplicar_cupon(self, codigo: str) -> None:
        self.input_cupon.fill(codigo)
        self.btn_aplicar_cupon.click()

    def quitar_cupon(self) -> None:
        self.btn_quitar_cupon.click()

    def continuar_a_pago(self) -> None:
        self.btn_ir_a_pago.click()
        expect(self.page.get_by_test_id("vista-pago")).to_be_visible()
