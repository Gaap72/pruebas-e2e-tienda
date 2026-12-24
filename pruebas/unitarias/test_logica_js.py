# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Pruebas unitarias sin navegador de la lógica pura en tienda/js/logica.js."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent.parent
RUTA_LOGICA = RAIZ / "tienda" / "js" / "logica.js"
RUTA_PRODUCTOS = RAIZ / "tienda" / "datos" / "productos.json"


def _ejecutar_node(codigo_js: str) -> object:
    if shutil.which("node") is None:
        pytest.skip("Node.js no está disponible en este entorno.")

    envoltura = (
        f"const logica = require({json.dumps(str(RUTA_LOGICA))});\n"
        f"const productos = require({json.dumps(str(RUTA_PRODUCTOS))});\n"
        f"const resultado = (() => {{\n{codigo_js}\n}})();\n"
        "console.log(JSON.stringify(resultado));\n"
    )
    proc = subprocess.run(
        ["node", "-e", envoltura],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


@pytest.mark.unitaria
def test_logica_js_cupones_y_totales_normales() -> None:
    datos = _ejecutar_node(
        """
        const valido = logica.validarCupon("  bienvenida10 ");
        const caducado = logica.validarCupon("VERANO2024");
        const invalido = logica.validarCupon("OTRO");
        const bajoUmbral = logica.calcularTotales([{ precio: 495, cantidad: 1 }], "BIENVENIDA10");
        const limiteExacto = logica.calcularTotales([{ precio: 250, cantidad: 2 }], "");
        return { valido, caducado, invalido, bajoUmbral, limiteExacto };
        """
    )
    assert datos["valido"]["valido"] is True
    assert datos["valido"]["porcentaje"] == 10
    assert datos["caducado"]["estado"] == "caducado"
    assert datos["invalido"]["estado"] == "invalido"

    assert datos["bajoUmbral"]["descuento"] == 49.5
    assert datos["bajoUmbral"]["envio"] == 75
    assert datos["bajoUmbral"]["total"] == 520.5

    assert datos["limiteExacto"]["subtotal"] == 500
    assert datos["limiteExacto"]["envio"] == 0
    assert datos["limiteExacto"]["envioGratis"] is True


@pytest.mark.unitaria
def test_logica_js_modo_bugs_inyecta_los_tres_fallos() -> None:
    datos = _ejecutar_node(
        """
        const cuponDoble = logica.calcularTotales(
          [{ precio: 190, cantidad: 1 }],
          "BIENVENIDA10",
          { modoBugs: true }
        );
        const envioLimite = logica.calcularTotales(
          [{ precio: 250, cantidad: 2 }],
          "",
          { modoBugs: true }
        );
        const pagoCpInvalido = logica.validarFormularioPago(
          {
            nombre: "Ana Morales",
            correo: "ana@ejemplo.com",
            direccion: "Calle Central 10",
            cp: "123",
            metodo: "Pago simulado (sin cobro)",
          },
          { modoBugs: true }
        );
        return { cuponDoble, envioLimite, pagoCpInvalido };
        """
    )
    assert datos["cuponDoble"]["descuento"] == 38
    assert datos["envioLimite"]["envio"] == 75
    assert datos["pagoCpInvalido"]["valido"] is True
