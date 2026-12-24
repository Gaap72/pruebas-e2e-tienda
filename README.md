# pruebas-e2e-tienda

[![Pruebas E2E](https://github.com/gaap72/pruebas-e2e-tienda/actions/workflows/e2e.yml/badge.svg)](https://github.com/gaap72/pruebas-e2e-tienda/actions/workflows/e2e.yml)
[![GitHub Pages](https://github.com/gaap72/pruebas-e2e-tienda/actions/workflows/pages.yml/badge.svg)](https://gaap72.github.io/pruebas-e2e-tienda/)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Python-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-blue.svg)](LICENSE)

Suite profesional de pruebas automáticas de extremo a extremo (**E2E**) construida con **Playwright para Python** y **pytest**, ejecutada sobre una tienda en línea ficticia de papelería (**Papelería Tinta y Papel**) incluida en el mismo repositorio.

- **Tienda demo en vivo (GitHub Pages):** <https://gaap72.github.io/pruebas-e2e-tienda/>
- **Tienda demo en modo con errores:** <https://gaap72.github.io/pruebas-e2e-tienda/?bugs=1>

![Tienda demo Papelería Tinta y Papel (ficticia) contra la que corren las pruebas](capturas/tienda.png)

---

## Qué demuestra este proyecto

- **Arquitectura Page Object Model (POM):** separación clara entre selectores/acciones (`pruebas/paginas/`) y reglas de negocio verificadas en cada prueba.
- **Fixtures reutilizables e independencia total:** servidor HTTP local automático en puerto libre, `BASE_URL` configurable para entornos publicados, limpieza de `localStorage`, sesión preautenticada, carrito precargado y emulación móvil.
- **Cobertura funcional y no funcional:** catálogo, búsqueda y filtros, detalle de producto con control de stock y cantidades enteras, carrito con persistencia, cupones, envío gratis en límite exacto, validaciones de formulario, compra completa, flujo 100 % por teclado (navegando con `Tab`, `Shift+Tab`, `Enter` y `Space`), comprobaciones básicas de accesibilidad (incluida retención de foco en el modal) y diseño responsive en móvil (`Pixel 7`).
- **Verificación de fallos controlados (`?bugs=1`):** modo con 3 defectos inyectados comprobados con 3 pruebas dedicadas (`@pytest.mark.xfail(strict=True, raises=AssertionError)`), que confirman primero el resultado erróneo exacto de cada bug y no dan verde si el navegador no arranca o si algún defecto desaparece.
- **Evidencias automáticas e integración continua:** captura de pantalla de página completa y trace de Playwright en fallos, informes JUnit XML aislados por ejecución, resumen Markdown automático para `$GITHUB_STEP_SUMMARY` y pruebas unitarias sin navegador.

---

## Tienda demo y publicación en GitHub Pages

La aplicación de demostración vive en `tienda/` (HTML, CSS y JavaScript puro, sin dependencias externas ni backend). Incluye:

- **12 productos ficticios** de papelería en 4 categorías (`Cuadernos`, `Escritura`, `Organización`, `Papel y notas`) cargados desde `tienda/datos/productos.json`, cada uno con su propia ilustración SVG generada a partir de `icono` y manejo explícito de errores si falla la carga del catálogo.
- **Carrito persistente** en `localStorage` (con validación de tipos ante datos corruptos), cantidades enteras acotadas al stock disponible, eliminación y persistencia al recargar.
- **Cupones de descuento:** `BIENVENIDA10` (10 %, insensible a mayúsculas y espacios), `VERANO2024` (caducado) y rechazo de códigos inválidos (limpiando el cupón previo o al vaciar el carrito para que mensaje y descuento coincidan siempre).
- **Envío gratis** a partir de **$500.00** (tarifa estándar de **$75.00** por debajo del umbral).
- **Pago simulado claramente identificado como demo:** no realiza cobros ni pide números de tarjeta; valida nombre, correo, dirección y código postal de 5 dígitos.
- **Inicio de sesión de prueba:** cuenta ficticia `demo@ejemplo.com` / `demo1234` con historial local de pedidos simulados.

### Decisión de publicación (`tienda/` -> `docs/`)

El código fuente de la tienda se mantiene en `tienda/` y se sincroniza hacia `docs/` mediante `python scripts/publicar_docs.py` (incluyendo `.nojekyll`). Así se separa el código de trabajo del artefacto publicado en GitHub Pages (desplegado mediante `.github/workflows/pages.yml`), y una prueba unitaria (`pruebas/unitarias/test_integridad_selectores.py`) verifica que ambas carpetas nunca queden desincronizadas.

---

## Estructura del proyecto

```text
pruebas-e2e-tienda/
├── .github/workflows/
│   ├── e2e.yml                 # CI: ruff, suite escritorio/móvil/unitarias y job de bugs
│   └── pages.yml               # Publicación automática de docs/ en GitHub Pages
├── docs/                       # Copia sincronizada de tienda/ para GitHub Pages
├── tienda/                     # Tienda demo (HTML, CSS, JS puro y JSON)
│   ├── index.html
│   ├── css/estilos.css
│   ├── datos/productos.json
│   └── js/
│       ├── logica.js           # Reglas de negocio puras (reutilizadas en tests unitarios)
│       └── app.js              # Interfaz, estado en localStorage y modo ?bugs=1
├── pruebas/
│   ├── conftest.py             # Servidor HTTP local, BASE_URL, PW_CANAL y fixtures
│   ├── datos.py                # Datos de prueba compartidos
│   ├── paginas/                # Page Object Model
│   │   ├── base.py
│   │   ├── catalogo.py
│   │   ├── producto.py
│   │   ├── carrito.py
│   │   ├── pago.py
│   │   ├── confirmacion.py
│   │   └── sesion.py
│   ├── test_catalogo.py        # Búsqueda, filtros por categoría y detalle
│   ├── test_carrito_cupones.py # Carrito, recarga, cupones y límite de envío gratis
│   ├── test_pago_compra.py     # Validaciones, compra feliz y flujo solo con teclado
│   ├── test_sesion.py          # Sesión válida/inválida, recarga e historial
│   ├── test_accesibilidad.py   # Etiquetas, alt, h1 único, jerarquía y foco visible
│   ├── test_movil.py           # Emulación móvil Pixel 7 y responsive
│   ├── test_modo_bugs.py       # Detección de los 3 fallos con ?bugs=1 (marcador bugs)
│   └── unitarias/              # Pruebas rápidas sin navegador
│       ├── test_resumen.py
│       ├── test_integridad_selectores.py
│       └── test_logica_js.py
├── scripts/
│   ├── publicar_docs.py        # Copia tienda/ -> docs/
│   └── resumen.py              # Convierte JUnit XML a resumen Markdown
├── pyproject.toml              # Configuración de pytest y ruff
├── requirements-dev.txt
└── LICENSE
```

---

## Ejecución en local

### 1. Instalar dependencias

```bash
pip install -r requirements-dev.txt
```

> **Nota sobre Node.js:** las 2 pruebas unitarias de `pruebas/unitarias/test_logica_js.py` ejecutan `tienda/js/logica.js` con `node`. Si Node.js no está disponible en el sistema, esas 2 pruebas se omiten automáticamente sin bloquear el resto de la suite.

### 2. Elegir navegador

- **Opción A — Usar el Chromium gestionado por Playwright (recomendado en entornos nuevos y CI):**

  ```bash
  python -m playwright install chromium
  python -B -m pytest -q -p no:cacheprovider
  ```

- **Opción B — Reutilizar Google Chrome ya instalado en tu equipo (`PW_CANAL=chrome`):**

  En PowerShell (Windows):

  ```powershell
  $env:PW_CANAL="chrome"
  python -B -m pytest -q -p no:cacheprovider
  ```

  En Bash (Linux / macOS):

  ```bash
  PW_CANAL=chrome python -B -m pytest -q -p no:cacheprovider
  ```

### 3. Ejecutar contra la versión publicada en GitHub Pages (`BASE_URL`)

Cuando `BASE_URL` está definida, la suite omite el servidor HTTP local y ejecuta las pruebas directamente contra la URL indicada:

```bash
BASE_URL=https://gaap72.github.io/pruebas-e2e-tienda/ python -B -m pytest -q -p no:cacheprovider
```

### 4. Comprobar estilo de código

```bash
python -m ruff check .
```

---

## Marcadores de pytest

La suite contiene **49 pruebas en total**: **46 activas por defecto** y **3 pruebas del modo con errores** excluidas por defecto.

| Marcador | Qué ejecuta | Comando |
| --- | --- | --- |
| `humo` | Flujos críticos rápidos (catálogo, detalle, carrito, envío gratis, compra, sesión) | `python -B -m pytest -m humo` |
| `regresion` | Cobertura ampliada de filtros, stock/enteros, cupones, `localStorage` corrupto, errores de carga, validaciones y teclado | `python -B -m pytest -m regresion` |
| `accesibilidad` | Etiquetas en inputs, imágenes con `alt`, único `h1`, orden de encabezados, foco visible y retención de foco en modal | `python -B -m pytest -m accesibilidad` |
| `movil` | Emulación de `Pixel 7` con `playwright.devices`, sin desbordamiento horizontal y prueba de detección de desbordamiento | `python -B -m pytest -m movil` |
| `unitaria` | Pruebas sin navegador de `scripts/resumen.py`, `data-testid`, `docs/` y `tienda/js/logica.js` (requiere Node.js para las 2 de JS) | `python -B -m pytest -m unitaria` |
| `bugs` | 3 pruebas `xfail(strict=True, raises=AssertionError)` contra `?bugs=1` (no corre por defecto) | `python -B -m pytest -m bugs` |

---

## Modo con errores (`?bugs=1`)

Para comprobar de forma repetible la detección de defectos conocidos, la tienda acepta `?bugs=1`, que inyecta **3 fallos controlados**:

1. **Cupón aplicado dos veces:** `BIENVENIDA10` descuenta 20 % en lugar de 10 % (`-$38.00` en vez de `-$19.00` sobre `$190.00`).
2. **Error de límite en envío gratis:** exige `subtotal > 500` en vez de `subtotal >= 500`, cobrando `$75.00` en un pedido exacto de `$500.00`.
3. **Código postal sin validación:** acepta códigos postales inválidos (como `123`) y confirma el pedido sin mostrar error.

Ejecuta las 3 pruebas dedicadas diseñadas para verificar cada uno de estos fallos:

```bash
python -B -m pytest -q -p no:cacheprovider -m bugs
```

Las 3 pruebas usan `@pytest.mark.xfail(strict=True, raises=AssertionError)`: primero verifican que aparezca el resultado erróneo exacto de cada bug y después ejecutan la aserción del comportamiento correcto, que debe fallar y se reporta como `XFAIL` (defecto detectado). Si el bug desaparece de la tienda o falla la preparación, la prueba termina en `FAILED`; si el navegador no arranca, en `ERROR`.

---

## Evidencias e informes

La configuración de `pyproject.toml` habilita automáticamente:

- **Capturas de pantalla de página completa en fallos:** `--screenshot=only-on-failure --full-page-screenshot`
- **Traces de Playwright en fallos:** `--tracing=retain-on-failure` (guardados en `resultados/evidencias/` e inspeccionables con `python -m playwright show-trace resultados/evidencias/<prueba>/trace.zip`)
- **Informe JUnit XML:** `--junitxml=resultados/junit.xml` (fuera de la carpeta `--output` para que ejecuciones consecutivas no borren informes previos)

Para generar un resumen Markdown a partir del JUnit XML:

```bash
python scripts/resumen.py resultados/junit.xml
```


---

## Integración continua (GitHub Actions)

El workflow [`.github/workflows/e2e.yml`](.github/workflows/e2e.yml) se ejecuta en cada `push`, `pull_request` y bajo demanda (`workflow_dispatch`) con permisos mínimos (`contents: read`):

1. **Job `pruebas-e2e`:** ejecuta `ruff check .`, instala Chromium con Playwright, corre la suite de escritorio/accesibilidad/unitarias (`--output=resultados/escritorio`) y la suite móvil (`--output=resultados/movil`), guarda ambos JUnit XML en `resultados/informes/`, publica los dos resúmenes en `$GITHUB_STEP_SUMMARY` y sube `resultados/` como artefacto si ocurre algún fallo.
2. **Job `deteccion-bugs`:** corre exclusivamente `-m bugs` contra `?bugs=1` (`--output=resultados/bugs`) y publica el resumen de fallos detectados.

El workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) ejecuta primero `ruff` y las suites de escritorio, accesibilidad, unitarias y móvil, y solo publica `docs/` en GitHub Pages si todas las pruebas pasan.

---

## Buenas prácticas aplicadas

- **Selectores estables (`data-testid`):** desacoplados de estilos CSS y textos cambiantes, con una prueba estática que verifica que todos los `data-testid` de los Page Objects existen en `tienda/`.
- **Cero esperas fijas:** todas las sincronizaciones usan aserciones auto-esperantes de Playwright (`expect(...)`), sin `time.sleep`.
- **Pruebas independientes:** cada caso parte de un navegador limpio sin restos de `localStorage`.
- **Separación de lógica pura:** las reglas de cálculo y validación viven en `tienda/js/logica.js`, permitiendo pruebas unitarias instantáneas además de la validación E2E.

---

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más detalles.

## Uso y atribución

Puedes usar este código bajo la licencia MIT, también en proyectos comerciales. La condición es conservar el aviso de copyright y el texto de la licencia. Si te sirve, se agradece una mención con enlace a [este repositorio](https://github.com/Gaap72/pruebas-e2e-tienda).

Los archivos llevan un encabezado de autoría y un identificador de origen (`gaap72-fp-536821be80`) que solo sirve para reconocer copias: es texto fijo y no recopila ni envía datos. Más en [NOTICE](NOTICE) y [CITATION.cff](CITATION.cff).

---

## English

### Overview

**pruebas-e2e-tienda** is an end-to-end (**E2E**) test automation portfolio project built with **Playwright for Python** and **pytest**, targeting a self-contained fictional stationery online store (**Papelería Tinta y Papel**) included in this repository.

- **Live demo store (GitHub Pages):** <https://gaap72.github.io/pruebas-e2e-tienda/>
- **Demo store with injected bugs:** <https://gaap72.github.io/pruebas-e2e-tienda/?bugs=1>

### What This Project Demonstrates

- **Page Object Model (POM):** clean separation between UI locators/actions (`pruebas/paginas/`) and test assertions.
- **Composable fixtures:** automatic local HTTP server on an ephemeral free port, configurable `BASE_URL` to test the deployed GitHub Pages site, clean `localStorage` state per test, pre-authenticated session, pre-populated cart, and mobile device emulation (`Pixel 7`).
- **Broad test coverage (49 tests total — 46 active by default + 3 bug-detection tests):**
  - Catalog search, accent-insensitive queries, category filters, distinct per-product SVG illustrations, catalog fetch error handling with retry, corrupt `localStorage` resilience, and product detail modal.
  - Cart item management with integer-only stock-bounded quantities, reload persistence via `localStorage`, coupon validation (`BIENVENIDA10`, expired `VERANO2024`, invalid codes clearing prior discounts, empty-cart coupon reset, whitespace/case normalization), and exact free-shipping threshold ($500.00).
  - Simulated checkout form (explicitly marked as demo, never requests real card numbers), accessible per-field validation, happy-path purchase, and genuine keyboard-only purchase flow (`Tab`, `Shift+Tab`, `Enter`, and `Space`).
  - Demo login (`demo@ejemplo.com` / `demo1234`), reload persistence, logout, and local order history.
  - Manual accessibility checks across all main views (labeled form controls, non-empty image `alt` attributes, single `h1`, heading hierarchy without skipped levels, visible focus indicators, and modal focus trap).
  - Responsive mobile checks on `Pixel 7` emulation verifying zero horizontal overflow (plus a regression check confirming real horizontal overflow is detected) and full checkout usability.
  - Browserless unit/static tests covering the JUnit Markdown summary script, `data-testid` integrity between Page Objects and the store, `docs/` sync, and pure JavaScript business logic (`tienda/js/logica.js`, requires Node.js — those 2 JS unit tests are automatically skipped if `node` is not installed).
- **Controlled Bug Mode (`?bugs=1`):** activates 3 controlled defects (coupon applied twice, free shipping checking `> 500` instead of `>= 500`, and skipped 5-digit postal code validation). Three dedicated tests marked `bugs` use `@pytest.mark.xfail(strict=True, raises=AssertionError)` and verify each exact buggy output before checking the expected contract, so a missing browser, a setup error, or a bug that is no longer present makes the run fail instead of being counted as `XFAIL`.

### Running Locally

Install dependencies:

```bash
pip install -r requirements-dev.txt
```

> **Node.js note:** `pruebas/unitarias/test_logica_js.py` runs `tienda/js/logica.js` via `node`. Without Node.js installed, those 2 unit tests are skipped automatically.

Run with Playwright's bundled Chromium:

```bash
python -m playwright install chromium
python -B -m pytest -q -p no:cacheprovider
```

Or reuse an existing local Google Chrome installation via `PW_CANAL=chrome`:

```bash
PW_CANAL=chrome python -B -m pytest -q -p no:cacheprovider
```

Run against the live GitHub Pages deployment:

```bash
BASE_URL=https://gaap72.github.io/pruebas-e2e-tienda/ python -B -m pytest -q -p no:cacheprovider
```

Run only the bug-detection suite (`?bugs=1`):

```bash
python -B -m pytest -q -p no:cacheprovider -m bugs
```

Run linting:

```bash
python -m ruff check .
```

### Artifacts & CI

- On test failure, Playwright automatically captures a full-page screenshot and a trace archive inside `resultados/evidencias/`, alongside a JUnit XML report (`resultados/junit.xml`).
- `scripts/resumen.py` parses JUnit XML into a Markdown summary suitable for `$GITHUB_STEP_SUMMARY`.
- `.github/workflows/e2e.yml` runs `ruff`, desktop/accessibility/unit tests, mobile tests (using separate `--output` directories and storing JUnit XMLs in `resultados/informes/`), and a separate job for `-m bugs`, uploading `resultados/` on failure.
- `.github/workflows/pages.yml` runs `ruff` and the E2E + unit suites first, and deploys `docs/` (synced from `tienda/` via `scripts/publicar_docs.py`) to GitHub Pages only when all checks pass.

### License

MIT License — see [LICENSE](LICENSE).

### Use and attribution

You may use this code under the MIT License, including in commercial projects, as long as you keep the copyright notice and the license text. If you find it useful, a mention linking to [this repository](https://github.com/Gaap72/pruebas-e2e-tienda) is appreciated.

Files carry an authorship header and an origin identifier (`gaap72-fp-536821be80`) whose only purpose is to recognize copies: it is fixed text and neither collects nor sends data. See [NOTICE](NOTICE) and [CITATION.cff](CITATION.cff).
