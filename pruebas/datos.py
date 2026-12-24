# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Datos de prueba compartidos por la suite E2E y pruebas unitarias."""

USUARIO_DEMO_CORREO = "demo@ejemplo.com"
USUARIO_DEMO_CONTRASENA = "demo1234"
USUARIO_DEMO_NOMBRE = "Persona Demo"

CUPON_VALIDO = "BIENVENIDA10"
CUPON_CADUCADO = "VERANO2024"
CUPON_INVALIDO = "NOEXISTE99"

# Productos clave del catálogo (coinciden con tienda/datos/productos.json)
PROD_CUADERNO_A5 = "cuaderno-punteado-a5"  # $190
PROD_LIBRETA_KRAFT = "libreta-kraft-bolsillo"  # $95
PROD_BITACORA = "bitacora-tapa-dura"  # $250
PROD_PLUMA_GEL = "pluma-gel-05"  # $45
PROD_ESTUCHE = "estuche-lona-minimalista"  # $150
PROD_ORGANIZADOR = "organizador-escritorio-bambu"  # $310
PROD_PLANIFICADOR = "planificador-semanal-mesa"  # $100

DATOS_PAGO_VALIDOS = {
    "nombre": "Ana Morales",
    "correo": "ana.morales@ejemplo.com",
    "direccion": "Av. Reforma 250, Col. Centro",
    "cp": "06000",
    "metodo": "Pago simulado (sin cobro)",
}
