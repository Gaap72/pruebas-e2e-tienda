# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Sincroniza la tienda demo desde tienda/ hacia docs/ para GitHub Pages."""

from __future__ import annotations

import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "tienda"
DESTINO = RAIZ / "docs"


def publicar_docs(origen: Path = ORIGEN, destino: Path = DESTINO) -> int:
    """Copia el contenido de tienda/ a docs/ y añade .nojekyll.

    Devuelve la cantidad de archivos copiados.
    """
    if not origen.is_dir():
        raise FileNotFoundError(f"No existe el directorio origen: {origen}")

    if destino.exists():
        shutil.rmtree(destino)

    shutil.copytree(origen, destino)
    (destino / ".nojekyll").write_text("", encoding="utf-8")

    return sum(1 for ruta in destino.rglob("*") if ruta.is_file())


def main() -> None:
    archivos = publicar_docs()
    print(f"Publicación completada: {archivos} archivos generados en {DESTINO.name}/")


if __name__ == "__main__":
    main()
