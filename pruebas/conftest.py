# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Fixtures compartidas y configuración de pytest para la suite E2E."""

from __future__ import annotations

import functools
import os
import re
import threading
from collections.abc import Generator
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlsplit, urlunsplit

import pytest
from playwright.sync_api import Browser, Page, Playwright, expect

from pruebas.datos import (
    PROD_CUADERNO_A5,
    PROD_ESTUCHE,
    USUARIO_DEMO_CONTRASENA,
    USUARIO_DEMO_CORREO,
)
from pruebas.paginas import PaginaCarrito, PaginaCatalogo, PaginaSesion

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_TIENDA = RAIZ_PROYECTO / "tienda"
DIR_RESULTADOS = RAIZ_PROYECTO / "resultados"


class _ManejadorSilencioso(SimpleHTTPRequestHandler):
    """Sirve archivos estáticos de la tienda sin ensuciar la salida de pytest."""

    def log_message(self, format: str, *args: object) -> None:
        return


def _agregar_parametro_url(url: str, clave: str, valor: str) -> str:
    partes = urlsplit(url)
    consulta = urlencode({clave: valor})
    if partes.query:
        consulta = f"{partes.query}&{consulta}"
    return urlunsplit((partes.scheme, partes.netloc, partes.path, consulta, partes.fragment))


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Excluye las pruebas marcadas con 'bugs' salvo que se soliciten con -m bugs."""
    expresion_marcador = (config.getoption("-m") or "").strip()
    if "bugs" in expresion_marcador:
        return

    deseleccionadas: list[pytest.Item] = []
    seleccionadas: list[pytest.Item] = []
    for item in items:
        if item.get_closest_marker("bugs") is not None:
            deseleccionadas.append(item)
        else:
            seleccionadas.append(item)

    if deseleccionadas:
        config.hook.pytest_deselected(items=deseleccionadas)
        items[:] = seleccionadas


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Generator[None]:
    """Guarda el resultado de cada fase en el nodo para capturar evidencias en fallos."""
    resultado = yield
    reporte = resultado.get_result()
    setattr(item, f"rep_{reporte.when}", reporte)


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    """Usa el canal configurado en PW_CANAL (ej. 'chrome' en local, Chromium en CI)."""
    canal = os.environ.get("PW_CANAL", "").strip()
    if canal:
        return {**browser_type_launch_args, "channel": canal}
    return browser_type_launch_args


@pytest.fixture(scope="session")
def url_base() -> Generator[str]:
    """Devuelve BASE_URL si está definida o levanta un servidor HTTP local para tienda/."""
    url_externa = os.environ.get("BASE_URL", "").strip()
    if url_externa:
        partes = urlsplit(url_externa)
        if not partes.query and not url_externa.endswith("/"):
            url_externa = f"{url_externa}/"
        yield url_externa
        return

    manejador = functools.partial(_ManejadorSilencioso, directory=str(DIR_TIENDA))
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), manejador)
    puerto = servidor.server_address[1]
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    try:
        yield f"http://127.0.0.1:{puerto}/"
    finally:
        servidor.shutdown()
        servidor.server_close()
        hilo.join(timeout=3)


def _abrir_pagina_limpia(page: Page, destino: str) -> Page:
    page.goto(destino, wait_until="domcontentloaded")
    page.evaluate("() => window.localStorage.clear()")
    page.reload(wait_until="domcontentloaded")
    page.locator('body[data-app-lista="true"]').wait_for(state="visible")
    return page


@pytest.fixture
def pagina_limpia(page: Page, url_base: str) -> Page:
    """Abre la tienda en estado limpio sin datos previos en localStorage."""
    return _abrir_pagina_limpia(page, url_base)


@pytest.fixture
def pagina_con_bugs(page: Page, url_base: str) -> Page:
    """Abre la tienda con ?bugs=1 activado y almacenamiento limpio."""
    destino = _agregar_parametro_url(url_base, "bugs", "1")
    pagina = _abrir_pagina_limpia(page, destino)
    pagina.get_by_test_id("indicador-bugs").wait_for(state="visible")
    return pagina


@pytest.fixture
def pagina_con_sesion(pagina_limpia: Page) -> Page:
    """Devuelve la tienda con el usuario ficticio demo ya autenticado."""
    sesion = PaginaSesion(pagina_limpia)
    sesion.ir_a_sesion()
    sesion.iniciar_sesion(USUARIO_DEMO_CORREO, USUARIO_DEMO_CONTRASENA)
    expect(sesion.usuario_activo).to_be_visible()
    sesion.ir_a_catalogo()
    return pagina_limpia


@pytest.fixture
def pagina_con_carrito(pagina_limpia: Page) -> Page:
    """Devuelve la tienda en la vista de carrito con dos productos precargados ($340)."""
    catalogo = PaginaCatalogo(pagina_limpia)
    catalogo.agregar_rapido(PROD_CUADERNO_A5)  # $190
    catalogo.agregar_rapido(PROD_ESTUCHE)  # $150
    expect(catalogo.contador_carrito).to_have_text("2")
    catalogo.ir_a_carrito()
    carrito = PaginaCarrito(pagina_limpia)
    expect(carrito.resumen_subtotal).to_have_text("$340.00")
    return pagina_limpia


@pytest.fixture
def pagina_movil(
    browser: Browser,
    playwright: Playwright,
    url_base: str,
    request: pytest.FixtureRequest,
) -> Generator[Page]:
    """Emula un dispositivo móvil (Pixel 7) y guarda captura y trace si falla la prueba."""
    dispositivo = dict(playwright.devices["Pixel 7"])
    contexto = browser.new_context(**dispositivo)
    contexto.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = contexto.new_page()

    try:
        _abrir_pagina_limpia(page, url_base)
        yield page
    finally:
        rep_call = getattr(request.node, "rep_call", None)
        fallo = bool(rep_call and rep_call.failed)
        if fallo:
            nombre_seguro = re.sub(r"[^A-Za-z0-9_.-]+", "-", request.node.nodeid)
            dir_salida = Path(request.config.getoption("--output") or DIR_RESULTADOS)
            carpeta_evidencia = dir_salida / nombre_seguro
            carpeta_evidencia.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(carpeta_evidencia / "fallo-movil.png"), full_page=True)
            contexto.tracing.stop(path=str(carpeta_evidencia / "trace.zip"))
        else:
            contexto.tracing.stop()
        contexto.close()
