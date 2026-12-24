# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas unitarias para scripts/resumen.py."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.resumen import analizar_junit, formatear_markdown, main

JUNIT_MUESTRA = """<?xml version="1.0" encoding="utf-8"?>
<testsuites>
  <testsuite name="pytest" tests="5" errors="1" failures="1" skipped="2" time="4.25">
    <testcase classname="pruebas.test_catalogo" name="test_ok" time="1.0"/>
    <testcase classname="pruebas.test_carrito" name="test_falla" time="1.1">
      <failure message="AssertionError: total esperado $450.00">detalle</failure>
    </testcase>
    <testcase classname="pruebas.test_pago" name="test_error" time="0.5">
      <error message="RuntimeError: fallo en fixture">detalle</error>
    </testcase>
    <testcase classname="pruebas.test_modo_bugs" name="test_bug" time="0.9">
      <skipped type="pytest.xfail" message="Bug #1 detectado"/>
    </testcase>
    <testcase classname="pruebas.test_otro" name="test_omitida" time="0.75">
      <skipped type="pytest.skip" message="Omitida manualmente"/>
    </testcase>
  </testsuite>
</testsuites>
"""


@pytest.mark.unitaria
def test_analizar_junit_clasifica_todos_los_estados(tmp_path: Path) -> None:
    archivo_xml = tmp_path / "junit.xml"
    archivo_xml.write_text(JUNIT_MUESTRA, encoding="utf-8")

    resumen = analizar_junit(archivo_xml)

    assert resumen.total == 5
    assert resumen.aprobadas == 1
    assert resumen.fallidas == 1
    assert resumen.errores == 1
    assert resumen.xfail == 1
    assert resumen.omitidas == 1
    assert resumen.duracion_seg == pytest.approx(4.25)
    assert len(resumen.detalles) == 3


@pytest.mark.unitaria
def test_formatear_markdown_incluye_tabla_y_detalles(tmp_path: Path) -> None:
    archivo_xml = tmp_path / "junit.xml"
    archivo_xml.write_text(JUNIT_MUESTRA, encoding="utf-8")

    resumen = analizar_junit(archivo_xml)
    salida = formatear_markdown(resumen, titulo="Reporte CI")

    assert "## Reporte CI" in salida
    assert "| Aprobadas | 1 |" in salida
    assert "| Fallidas | 1 |" in salida
    assert "| XFail (bugs detectados) | 1 |" in salida
    assert "AssertionError: total esperado $450.00" in salida


@pytest.mark.unitaria
def test_cli_resumen_escribe_archivo_de_salida(tmp_path: Path) -> None:
    archivo_xml = tmp_path / "junit.xml"
    archivo_md = tmp_path / "resumen.md"
    archivo_xml.write_text(JUNIT_MUESTRA, encoding="utf-8")

    codigo = main([str(archivo_xml), "--titulo", "Salida CI", "--salida", str(archivo_md)])
    assert codigo == 0
    contenido = archivo_md.read_text(encoding="utf-8")
    assert "## Salida CI" in contenido
    assert "**Estado:** Con fallos" in contenido


@pytest.mark.unitaria
def test_cli_resumen_devuelve_error_si_falta_xml(tmp_path: Path) -> None:
    codigo = main([str(tmp_path / "inexistente.xml")])
    assert codigo == 1
