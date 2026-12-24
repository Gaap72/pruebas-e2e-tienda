# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas estáticas sin navegador: integridad de data-testid, catálogo JSON y docs/."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent.parent
DIR_TIENDA = RAIZ / "tienda"
DIR_DOCS = RAIZ / "docs"
DIR_PAGINAS = RAIZ / "pruebas" / "paginas"


def _extraer_testids_estaticos_de_page_objects() -> set[str]:
    """Recoge los data-testid literales (y prefijos dinámicos) usados en pruebas/paginas/."""
    encontrados: set[str] = set()
    patron_literal = re.compile(r'get_by_test_id\(\s*"([a-z0-9-]+)"\s*\)')
    patron_prefijo = re.compile(r'get_by_test_id\(\s*f"([a-z0-9-]+-)\{')
    patron_mapa = re.compile(r'"(categoria-[a-z0-9-]+)"')

    for archivo in DIR_PAGINAS.glob("*.py"):
        texto = archivo.read_text(encoding="utf-8")
        encontrados.update(patron_literal.findall(texto))
        encontrados.update(patron_prefijo.findall(texto))
        encontrados.update(patron_mapa.findall(texto))

    return encontrados


@pytest.mark.unitaria
def test_todos_los_data_testid_de_page_objects_existen_en_tienda() -> None:
    html = (DIR_TIENDA / "index.html").read_text(encoding="utf-8")
    js = (DIR_TIENDA / "js" / "app.js").read_text(encoding="utf-8")
    fuente_combinada = html + "\n" + js

    testids = _extraer_testids_estaticos_de_page_objects()
    assert testids, "No se encontraron data-testid en pruebas/paginas/"

    faltantes: list[str] = []
    for testid in sorted(testids):
        if testid.endswith("-"):
            if f'"{testid}"' not in fuente_combinada:
                faltantes.append(testid)
        else:
            en_html = f'data-testid="{testid}"' in html
            en_js = f'"{testid}"' in js
            if not (en_html or en_js):
                faltantes.append(testid)

    assert faltantes == [], f"Selectores data-testid inexistentes en tienda/: {faltantes}"


@pytest.mark.unitaria
def test_catalogo_productos_json_tiene_estructura_valida() -> None:
    productos = json.loads((DIR_TIENDA / "datos" / "productos.json").read_text(encoding="utf-8"))
    js_app = (DIR_TIENDA / "js" / "app.js").read_text(encoding="utf-8")
    assert len(productos) == 12

    ids_vistos: set[str] = set()
    iconos_vistos: set[str] = set()
    campos_requeridos = {
        "id",
        "sku",
        "nombre",
        "categoria",
        "precio",
        "stock",
        "icono",
        "descripcion",
    }

    for producto in productos:
        assert campos_requeridos.issubset(producto.keys())
        assert producto["id"] not in ids_vistos
        ids_vistos.add(producto["id"])
        assert producto["icono"] not in iconos_vistos
        iconos_vistos.add(producto["icono"])
        assert f'case "{producto["icono"]}":' in js_app
        assert producto["precio"] > 0
        assert producto["stock"] > 0


@pytest.mark.unitaria
def test_carpeta_docs_esta_sincronizada_con_tienda() -> None:
    assert DIR_DOCS.is_dir(), "Ejecuta scripts/publicar_docs.py para generar docs/"
    assert (DIR_DOCS / ".nojekyll").is_file()

    for archivo_origen in DIR_TIENDA.rglob("*"):
        if archivo_origen.is_file():
            relativo = archivo_origen.relative_to(DIR_TIENDA)
            archivo_docs = DIR_DOCS / relativo
            assert archivo_docs.is_file(), f"Falta en docs/: {relativo}"
            assert archivo_docs.read_bytes() == archivo_origen.read_bytes(), (
                f"Desincronizado entre tienda/ y docs/: {relativo}"
            )
