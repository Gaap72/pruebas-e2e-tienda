# SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
# SPDX-License-Identifier: MIT
# https://github.com/Gaap72/pruebas-e2e-tienda · gaap72-fp-536821be80
"""Comprobaciones manuales básicas de accesibilidad sin librerías externas."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from pruebas.datos import PROD_CUADERNO_A5
from pruebas.paginas import PaginaCarrito, PaginaCatalogo, PaginaProducto, PaginaSesion

SCRIPT_AUDITORIA_A11Y = """
() => {
  const esVisible = (el) => {
    const estilo = window.getComputedStyle(el);
    if (estilo.display === 'none' || estilo.visibility === 'hidden') return false;
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  };

  // 1. Entradas visibles con etiqueta asociada o aria-label.
  const camposSinEtiqueta = [];
  for (const campo of document.querySelectorAll('input, select, textarea')) {
    if (!esVisible(campo)) continue;
    const tieneFor = campo.id && document.querySelector(`label[for="${campo.id}"]`);
    const envueltoEnLabel = Boolean(campo.closest('label'));
    const tieneAria = Boolean(
      campo.getAttribute('aria-label') || campo.getAttribute('aria-labelledby')
    );
    if (!tieneFor && !envueltoEnLabel && !tieneAria) {
      camposSinEtiqueta.push(campo.outerHTML.slice(0, 120));
    }
  }

  // 2. Imágenes visibles con texto alternativo no vacío y cargadas correctamente.
  const imagenesInvalidas = [];
  for (const img of document.querySelectorAll('img')) {
    if (!esVisible(img)) continue;
    const alt = (img.getAttribute('alt') || '').trim();
    if (!alt || !img.complete || img.naturalWidth === 0) {
      imagenesInvalidas.push({ alt, complete: img.complete, width: img.naturalWidth });
    }
  }

  // 3. Exactamente un h1 visible y jerarquía sin saltos (ej. h1 -> h3).
  const encabezados = Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, h6'))
    .filter((h) => {
      // Incluye encabezados sr-only dentro de vistas activas; excluye ancestros con display:none.
      let actual = h;
      while (actual && actual !== document.body) {
        if (window.getComputedStyle(actual).display === 'none') return false;
        actual = actual.parentElement;
      }
      return true;
    })
    .map((h) => Number(h.tagName.slice(1)));

  const totalH1 = encabezados.filter((nivel) => nivel === 1).length;
  const saltos = [];
  for (let i = 1; i < encabezados.length; i += 1) {
    if (encabezados[i] - encabezados[i - 1] > 1) {
      saltos.push(`h${encabezados[i - 1]} -> h${encabezados[i]}`);
    }
  }

  return {
    camposSinEtiqueta,
    imagenesInvalidas,
    totalH1,
    encabezados,
    saltos,
  };
}
"""


def _verificar_vista_accesible(page: Page, nombre_vista: str) -> None:
    reporte = page.evaluate(SCRIPT_AUDITORIA_A11Y)
    assert reporte["camposSinEtiqueta"] == [], (
        f"[{nombre_vista}] Campos sin etiqueta: {reporte['camposSinEtiqueta']}"
    )
    assert reporte["imagenesInvalidas"] == [], (
        f"[{nombre_vista}] Imágenes sin alt o rotas: {reporte['imagenesInvalidas']}"
    )
    assert reporte["totalH1"] == 1, (
        f"[{nombre_vista}] Se esperaba 1 h1 visible, se encontraron {reporte['totalH1']}"
    )
    assert reporte["saltos"] == [], (
        f"[{nombre_vista}] Saltos de jerarquía de encabezados: {reporte['saltos']} "
        f"(orden: {reporte['encabezados']})"
    )


@pytest.mark.accesibilidad
def test_accesibilidad_en_todas_las_vistas_principales(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    carrito = PaginaCarrito(pagina_limpia)
    sesion = PaginaSesion(pagina_limpia)

    # Catálogo
    _verificar_vista_accesible(pagina_limpia, "catalogo")

    # Modal de detalle de producto
    catalogo.abrir_detalle(PROD_CUADERNO_A5)
    _verificar_vista_accesible(pagina_limpia, "detalle_producto")
    pagina_limpia.keyboard.press("Escape")

    # Carrito con producto
    catalogo.agregar_rapido(PROD_CUADERNO_A5)
    catalogo.ir_a_carrito()
    _verificar_vista_accesible(pagina_limpia, "carrito")

    # Pago simulado
    carrito.continuar_a_pago()
    _verificar_vista_accesible(pagina_limpia, "pago")

    # Sesión
    sesion.ir_a_sesion()
    _verificar_vista_accesible(pagina_limpia, "sesion")


@pytest.mark.accesibilidad
def test_foco_visible_en_elementos_interactivos(pagina_limpia: Page) -> None:
    selectores = [
        '[data-testid="nav-catalogo"]',
        '[data-testid="buscador-input"]',
        '[data-testid="categoria-cuadernos"]',
        f'[data-testid="agregar-producto-{PROD_CUADERNO_A5}"]',
    ]

    for selector in selectores:
        elemento = pagina_limpia.locator(selector)
        elemento.focus()
        estilo_foco = elemento.evaluate(
            """(el) => {
                const s = window.getComputedStyle(el);
                return {
                    outlineStyle: s.outlineStyle,
                    outlineWidth: parseFloat(s.outlineWidth) || 0,
                    boxShadow: s.boxShadow,
                };
            }"""
        )
        tiene_indicador = (
            estilo_foco["outlineStyle"] != "none" and estilo_foco["outlineWidth"] >= 2
        ) or estilo_foco["boxShadow"] != "none"
        assert tiene_indicador, f"Elemento sin foco visible ({selector}): {estilo_foco}"


@pytest.mark.accesibilidad
def test_modal_detalle_retiene_el_foco_con_teclado(pagina_limpia: Page) -> None:
    catalogo = PaginaCatalogo(pagina_limpia)
    detalle = PaginaProducto(pagina_limpia)

    catalogo.abrir_detalle(PROD_CUADERNO_A5)
    expect(detalle.btn_cerrar).to_be_focused()

    # Al avanzar y retroceder con Tab, el foco siempre debe permanecer dentro del diálogo modal.
    for _ in range(5):
        pagina_limpia.keyboard.press("Tab")
        dentro = pagina_limpia.evaluate(
            """() => {
                const modal = document.querySelector('[data-testid="detalle-producto"]');
                return Boolean(modal && modal.contains(document.activeElement));
            }"""
        )
        assert dentro, "El foco salió del modal al presionar Tab."

    for _ in range(3):
        pagina_limpia.keyboard.press("Shift+Tab")
        dentro = pagina_limpia.evaluate(
            """() => {
                const modal = document.querySelector('[data-testid="detalle-producto"]');
                return Boolean(modal && modal.contains(document.activeElement));
            }"""
        )
        assert dentro, "El foco salió del modal al presionar Shift+Tab."

    pagina_limpia.keyboard.press("Escape")
    expect(detalle.modal).to_be_hidden()
    expect(pagina_limpia.get_by_test_id(f"ver-detalle-{PROD_CUADERNO_A5}")).to_be_focused()
