# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Genera un resumen en Markdown a partir de un informe JUnit XML de pytest."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CasoDetalle:
    """Información resumida de un caso fallido o esperado como fallo."""

    nombre: str
    estado: str
    mensaje: str


@dataclass
class ResumenJUnit:
    """Totales y detalles extraídos de un reporte JUnit XML."""

    total: int = 0
    aprobadas: int = 0
    fallidas: int = 0
    errores: int = 0
    omitidas: int = 0
    xfail: int = 0
    duracion_seg: float = 0.0
    detalles: list[CasoDetalle] = field(default_factory=list)


def analizar_junit(ruta_xml: Path) -> ResumenJUnit:
    """Analiza un archivo JUnit XML y devuelve las métricas estructuradas."""
    if not ruta_xml.is_file():
        raise FileNotFoundError(f"No se encontró el informe JUnit: {ruta_xml}")

    arbol = ET.parse(ruta_xml)
    raiz = arbol.getroot()

    suites = [raiz] if raiz.tag == "testsuite" else list(raiz.findall("testsuite"))
    resumen = ResumenJUnit()

    for suite in suites:
        resumen.duracion_seg += float(suite.attrib.get("time", "0") or 0.0)
        for caso in suite.findall("testcase"):
            resumen.total += 1
            clase = caso.attrib.get("classname", "")
            nombre = caso.attrib.get("name", "sin_nombre")
            etiqueta = f"{clase}::{nombre}" if clase else nombre

            fallo = caso.find("failure")
            error = caso.find("error")
            omitido = caso.find("skipped")

            if fallo is not None:
                resumen.fallidas += 1
                msg = fallo.attrib.get("message") or (fallo.text or "").strip().splitlines()[0:1]
                texto_msg = msg[0] if isinstance(msg, list) and msg else str(msg or "Fallo")
                resumen.detalles.append(CasoDetalle(etiqueta, "FALLO", texto_msg))
            elif error is not None:
                resumen.errores += 1
                msg = error.attrib.get("message") or "Error durante la ejecución"
                resumen.detalles.append(CasoDetalle(etiqueta, "ERROR", msg))
            elif omitido is not None:
                tipo = (omitido.attrib.get("type") or "").lower()
                msg = omitido.attrib.get("message") or ""
                if "xfail" in tipo or "xfail" in msg.lower():
                    resumen.xfail += 1
                    resumen.detalles.append(CasoDetalle(etiqueta, "XFAIL", msg or "Fallo esperado"))
                else:
                    resumen.omitidas += 1
            else:
                resumen.aprobadas += 1

    return resumen


def formatear_markdown(resumen: ResumenJUnit, titulo: str = "Resumen de pruebas E2E") -> str:
    """Construye un resumen Markdown listo para consola o GITHUB_STEP_SUMMARY."""
    sin_fallos = resumen.fallidas == 0 and resumen.errores == 0
    estado_general = "Correcto" if sin_fallos else "Con fallos"
    lineas = [
        f"## {titulo}",
        "",
        f"**Estado:** {estado_general} · **Duración:** {resumen.duracion_seg:.2f} s",
        "",
        "| Métrica | Cantidad |",
        "| --- | ---: |",
        f"| Total | {resumen.total} |",
        f"| Aprobadas | {resumen.aprobadas} |",
        f"| Fallidas | {resumen.fallidas} |",
        f"| Errores | {resumen.errores} |",
        f"| XFail (bugs detectados) | {resumen.xfail} |",
        f"| Omitidas | {resumen.omitidas} |",
        "",
    ]

    if resumen.detalles:
        lineas.append("### Detalle de incidencias y xfails")
        lineas.append("")
        for item in resumen.detalles:
            mensaje_limpio = item.mensaje.replace("\n", " ").strip()
            lineas.append(f"- **[{item.estado}]** `{item.nombre}`: {mensaje_limpio}")
        lineas.append("")

    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lee un archivo JUnit XML y genera un resumen en Markdown."
    )
    parser.add_argument(
        "xml",
        nargs="?",
        default="resultados/junit.xml",
        help="Ruta del archivo JUnit XML (por defecto: resultados/junit.xml).",
    )
    parser.add_argument(
        "--titulo",
        default="Resumen de pruebas E2E",
        help="Título del encabezado Markdown.",
    )
    parser.add_argument(
        "--salida",
        default=None,
        help="Archivo donde anexar el Markdown (ej. $GITHUB_STEP_SUMMARY).",
    )
    args = parser.parse_args(argv)

    try:
        resumen = analizar_junit(Path(args.xml))
    except (FileNotFoundError, ET.ParseError) as exc:
        print(f"Error al procesar JUnit XML: {exc}", file=sys.stderr)
        return 1

    markdown = formatear_markdown(resumen, titulo=args.titulo)
    if args.salida:
        destino = Path(args.salida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        with destino.open("a", encoding="utf-8") as archivo:
            archivo.write(markdown + "\n")
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
