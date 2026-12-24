# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Page Objects de la tienda demo Papelería Tinta y Papel."""

from pruebas.paginas.base import PaginaBase
from pruebas.paginas.carrito import PaginaCarrito
from pruebas.paginas.catalogo import PaginaCatalogo
from pruebas.paginas.confirmacion import PaginaConfirmacion
from pruebas.paginas.pago import PaginaPago
from pruebas.paginas.producto import PaginaProducto
from pruebas.paginas.sesion import PaginaSesion

__all__ = [
    "PaginaBase",
    "PaginaCatalogo",
    "PaginaProducto",
    "PaginaCarrito",
    "PaginaPago",
    "PaginaConfirmacion",
    "PaginaSesion",
]
