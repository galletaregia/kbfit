# KBFit

> Comprime imágenes a un **tamaño exacto en KB**, en tu navegador, sin subir nada a ningún servidor.

Una herramienta web pequeña para un problema real y repetido: formularios, portales de empleo/visados, MMS y marketplaces rechazan fotos que pesan demasiado, y ajustar la calidad "a ojo" no funciona porque el peso final de un JPG no es predecible. KBFit itera automáticamente hasta encontrar el mayor tamaño posible por debajo del límite.

**Sin dependencias, sin backend, sin APIs de pago. Funciona en hosting estático gratuito.**

---

## Índice

- [Instalación y uso](#instalación-y-uso)
- [Despliegue](#despliegue)
- [Funcionalidades](#funcionalidades)
- [Cómo funciona el motor](#cómo-funciona-el-motor)
- [Estructura de archivos](#estructura-de-archivos)
- [Pruebas](#pruebas)
- [Monetización](#monetización)
- [Cómo atraer a los primeros usuarios sin publicidad paga](#cómo-atraer-a-los-primeros-usuarios-sin-publicidad-paga)
- [Limitaciones y decisiones de diseño](#limitaciones-y-decisiones-de-diseño)
- [Investigación y fuentes](#investigación-y-fuentes)

---

## Instalación y uso

No hay npm, ni build, ni base de datos. Son tres archivos estáticos.

### Opción 1: abrir directamente

```bash
# Clonar/copiar la carpeta y abrir index.html en el navegador
start index.html          # Windows
open index.html           # macOS
xdg-open index.html       # Linux
```

### Opción 2: servidor local (recomendado)

```bash
cd kbfit
python -m http.server 8000
# Visita http://localhost:8000
```

También funciona con `npx serve` o cualquier servidor estático.

### Uso rápido

1. Arrastra una o varias imágenes al recuadro (o pulsa para seleccionarlas).
2. Escribe el límite en KB (o pulsa un preset: 20 / 50 / 100 / 200 / 500).
3. Opcionalmente abre **Opciones avanzadas** para fijar dimensiones máximas o cambiar a WebP.
4. Pulsa **Comprimir imágenes**.
5. Descarga cada archivo o todo el lote en un `.zip`.

**Atajos por URL:** `?kb=50`, `?kb=20&w=400&h=514`, `?kb=50&w=400&h=514&crop=1` (recorte exacto), `?kb=100&format=image/webp`.

---

## Despliegue

**Ya está desplegado y funcionando con GitHub Pages (gratis):**

- Repositorio: `https://github.com/galletaregia/kbfit`
- Sitio: **https://galletaregia.github.io/kbfit/**
- Idiomas: `/kbfit/` · `/kbfit/en/` · `/kbfit/fr/` · `/kbfit/pt/`
- Fuente: rama `main`, carpeta raíz. HTTPS forzado por GitHub.
- Cada push a `main` vuelve a publicar el sitio automáticamente.

Cualquier otro hosting estático sirve:

| Hosting | Pasos |
|---|---|
| **Cloudflare Pages** | Conectar repo → framework "None" → build command vacío → directorio `kbfit` |
| **GitHub Pages** | Settings → Pages → Deploy from a branch → `/kbfit` (o mover los archivos a la raíz) |
| **Netlify** | Arrastrar la carpeta a Netlify Drop |
| **Cualquier VPS/shared hosting** | Copiar `index.html`, `styles.css`, `app.js`, `zip.js` al document root |

No hay variables de entorno ni secretos. Coste: **0 €/mes** en los planes gratuitos.

> Recomendación: servidor con HTTPS y cabeceras `Cache-Control` largas para los archivos JS/CSS.

---

## Funcionalidades

- Tamaño objetivo en KB con presets y vista previa del objetivo en bytes.
- Rango opcional mínimo–máximo (algunos portales exigen, p. ej., 20–50 KB).
- Límite de ancho/alto en píxeles (útil cuando el portal exige 400×514, 600×600…), con opción de **recortar para dar las dimensiones exactas** (por defecto se conserva la proporción).
- Salida **JPG** (compatible con casi todo) o **WebP** (conserva transparencia).
- Procesamiento por lotes con barra de progreso y descarga `.zip`.
- Eliminación de metadatos por defecto; opción de conservar los segmentos EXIF del original.
- Indicador de ahorro porcentual, dimensiones finales y calidad usada.
- Interfaz responsive, accesible (teclado en la zona de arrastre), sin rastreadores.
- Funciona sin conexión después de la primera carga.

---

## Cómo funciona el motor

La idea clave está en `app.js → compressOne()`:

1. Se decoderiza la imagen con `createImageBitmap` (respetando la orientación EXIF).
2. Se dibuja en un `<canvas>` (fondo blanco para JPG, transparencia para WebP).
3. Se hace una **búsqueda binaria sobre el nivel de calidad** (10 pasos en JPG, 6 en WebP —la codificación WebP es ~14× más lenta—) para encontrar el mayor valor que deja el blob por debajo del objetivo.
4. Si ni con calidad 0.02 cabe, se reduce la resolución un 20 % y se repite (hasta 18 iteraciones).
5. Si se pidió conservar EXIF, se reinsertan los segmentos APPn del original tras el marker SOI.
6. Si se pidió un mínimo y el resultado quedó corto, se rellena con bytes inertes tras el EOI del JPG (los decodificadores los ignoran).

Esto resuelve exactamente el problema descrito en [r/learnpython](https://www.reddit.com/r/learnpython/comments/13opm8l/need_to_resize_multiple_images_to_a_specific_size): *"it's almost impossible to tell a priori how big the image is going to be… iterate through different quality levels"*.

`zip.js` es un escritor ZIP mínimo (método *store*, con CRC32 implementado a mano) para empaquetar el lote sin librerías externas.

---

## Idiomas (es / en / fr / pt)

Hay **cuatro páginas estáticas reales**, no un cambio de texto por JavaScript:

```
/index.html      español   (fuente)
/en/index.html   inglés
/fr/index.html   francés
/pt/index.html   portugués
```

Cada una tiene `<html lang>`, título, descripción, `og:locale`, canonical, JSON-LD y todo el contenido traducido en el HTML. Las cuatro comparten `styles.css`, `app.js` y `zip.js`; `app.js` elige sus textos dinámicos (contador, botón, progreso, unidades KB/Ko) según `document.documentElement.lang`.

**Selector de banderas:** enlaces `<a hreflang>` reales con banderas SVG (las banderas emoji se muestran como letras en Windows). El idioma actual lleva `aria-current="page"` y `class="is-current"`. Al ser enlaces, los rastreadores descubren las versiones alternativas.

**SEO multidioma:** las cuatro páginas tienen los mismos 5 `link rel="alternate" hreflang` (es/en/fr/pt/x-default) y el `sitemap.xml` declara las cuatro URLs con sus `xhtml:link`. Canonical propio por idioma. Nunca se usa `?lang=` ni contenido oculto.

### Regenerar las traducciones

```bash
python tests/build_locales.py     # genera en/, fr/ y pt/ desde index.html
python tests/check_locales.py     # valida lang, canonical, hreflang, JSON-LD, rutas y restos de español
```

Para cambiar textos, edita `index.html` (español) y los diccionarios `HEAD`/`TEXT` de `tests/build_locales.py`, y vuelve a generar. `app.js` contiene los textos dinámicos en `I18N`.

> Al publicar, sustituye `https://galletaregia.github.io/kbfit/` por tu dominio en `index.html`, las tres páginas, `robots.txt` y `sitemap.xml` (o cambia `DOMAIN` en el generador y vuelve a ejecutarlo).

---

## Dirección de diseño

Se descartó deliberadamente el aspecto "SaaS genérico" (fondo navy, glow, texto degradado, tarjetas de cristal). La interfaz usa una dirección **papel/tinta con acento editorial**:

- **Superficie:** papel cálido `#F3F0E9` con grano SVG muy sutil; superficie `#FBF9F4`; reglas de 1 px en vez de sombras grandes.
- **Tipografía:** serif de periódico (`Iowan Old Style`/Palatino/Georgia) para títulos y cifras; sans para controles; mono para etiquetas y medidas. Sin Inter/Roboto/Arial como tipografía principal.
- **Color:** tinta `#171614`, un solo acento `#B93F26` (vermilión) para foco, acento y ahorro; verde `#1E5148` para el resultado. Sin gradientes.
- **Composición:** cabecera con regla gruesa, hero asimétrico con una "ficha" de antes/después como etiqueta impresa, paneles con borde superior grueso, listas con separadores en vez de tarjetas apiladas.
- **Microinteracciones:** transiciones de 130 ms sobre propiedades concretas (nunca `transition: all`), `scale(.96)` al pulsar, foco visible de 2 px, números `tabular-nums`, `text-wrap: balance/pretty`, `prefers-reduced-motion`. Sin animaciones en interacciones frecuentes.
- **Sin fuentes externas:** la página funciona sin conexión y no hace peticiones a terceros.

La decisión se apoyó en los skills `ui-ux-pro-max` (estilos `e-ink-paper` y `brutalism`, pareja tipográfica editorial) y `make-interfaces-feel-better` (radio concéntrico, tabular-nums, scale 0.96, interrupibilidad). La recomendación por defecto del generador de sistemas (Claymorphism violeta) se descartó por ser precisamente el cliché a evitar.

---

## SEO, metadatos y accesibilidad

### Dominio y canonical

El canonical, los hreflang, OG/Twitter y el JSON-LD ya apuntan a `https://galletaregia.github.io/kbfit/`, igual que `robots.txt` y `sitemap.xml`. Si más adelante usas un dominio propio, cambia esa cadena en los cuatro HTML, `robots.txt`, `sitemap.xml` y la constante `DOMAIN` de `tests/build_locales.py`, y vuelve a generar.

### Qué se ha implementado

- **Metadatos:** título con palabra clave, description, `robots`/`googlebot` con `max-snippet` y `max-image-preview`, `canonical`, `hreflang="es"` + `x-default`, `theme-color`, `color-scheme`, Open Graph completo (incluido `og:image:alt` y dimensiones) y Twitter Card `summary_large_image`.
- **Datos estructurados (JSON-LD `@graph`):** `SoftwareApplication` (categoría `UtilitiesApplication`, precio 0, `featureList`, versión), `FAQPage` con las 5 preguntas visibles y `HowTo` con los 3 pasos visibles. El marcado coincide con el contenido de la página; no se inventan valoraciones ni premios.
- **Rastreo:** `robots.txt` permite a Googlebot, Bingbot y a los rastreadores de respuesta IA (GPTBot, PerplexityBot, ClaudeBot, Google-Extended, Applebot-Extended, cohere-ai); `sitemap.xml` y `llms.txt` incluidos.
- **HTML5 semántico:** `header`, `nav`, `main`, `section` con `aria-labelledby`, `aside`, `article`, `dl`, `table` con `caption`/`scope`, `details`/`summary`, un único `h1`, jerarquía `h2`→`h3` sin saltos.
- **Accesibilidad:** enlace de salto, `aria-describedby` en el input de archivos y en el objetivo, `role="status"` + `aria-live` en el progreso, `role="progressbar"` con `aria-valuenow`, `aria-busy` en resultados, `role="list"`/`listitem`, foco visible de 2 px, etiquetas visibles en todos los campos, `alt` decorativo vacío en miniaturas, dimensiones explícitas en imágenes para evitar CLS, `prefers-reduced-motion` y `text-size-adjust`.
- **Rendimiento:** scripts con `defer`, sin fuentes ni recursos de terceros, imágenes con `width`/`height`, CSS sin bloqueos externos.
- **Contenido extraíble:** bloque de definición en el hero, pasos numerados y tabla comparativa — los formatos que más se citan en respuestas de IA.

> Honestidad sobre los *rich results*: Google limitó los resultados enriquecidos de FAQ a sitios oficiales de salud/gobierno y retiró los de HowTo. El marcado sigue siendo válido y ayuda a motores y asistentes a entender la página, pero **no promete** badges en el SERP.

### Validación

```bash
python .opencode/skills/seo-audit/scripts/seo_checker.py --file kbfit/index.html
python .opencode/skills/schema-markup/scripts/schema_validator.py kbfit/index.html
python .opencode/skills/a11y-audit/scripts/a11y_scanner.py kbfit
python .opencode/skills/a11y-audit/scripts/contrast_checker.py '#6A655C' '#F3F0E9'
python -m http.server 8000   # y comprobar en el navegador
```

**Resultados obtenidos antes de la entrega:**

- `seo_checker.py`: **100/100** (título, descripción, H1 único, jerarquía, alt, enlaces, word count y viewport).
- `a11y_scanner.py` sobre `index.html`: **0 incidencias** WCAG 2.2 A/AA.
- `schema_validator.py`: FAQPage **100/100**, HowTo **100/100**. `SoftwareApplication` aparece como "unknown_type" porque el validador no tiene reglas cargadas para ese tipo; está verificado manualmente y el JSON parsea correctamente.
- Contraste medido con `contrast_checker.py`: texto apagado 5,08:1 sobre papel, acento 5,25:1, verde 8,58:1, botón 15,89:1. Se corrigió el placeholder (2,68:1 → 5,69:1) y los bordes de controles (1,98:1 → 3,30:1, umbral 3:1 de componentes UI).
- Navegador: 0 errores de consola; 1,46 MB → 50 KB con `aria-busy`, `role=listitem`, `aria-valuenow=100` y miniaturas con dimensiones explícitas.

Tras publicar: [Rich Results Test](https://search.google.com/test/rich-results), [Schema Validator](https://validator.schema.org) y Search Console.

### Imagen Open Graph

`og-image.png` (1200×630) se genera con:

```bash
pip install pillow
python tests/generate_og.py og-image.png
```

---

## Estructura de archivos

```
kbfit/
├── index.html                 # Español (fuente) + metadatos + JSON-LD + FAQ
├── en/index.html              # Inglés
├── fr/index.html              # Francés
├── pt/index.html              # Portugués
├── styles.css                 # Diseño papel/tinta responsive, sin frameworks
├── app.js                     # Motor de compresión, UI, lotes y textos I18N
├── zip.js                     # Escritor ZIP sin dependencias
├── robots.txt                 # Motores de búsqueda y bots de IA
├── sitemap.xml                # 4 URLs + hreflang (dominio de ejemplo)
├── llms.txt                   # Resumen para asistentes con IA
├── og-image.png               # Imagen Open Graph 1200×630
├── README.md                  # Este archivo
├── RESEARCH.md                # Investigación, evaluación y decisión
└── tests/
    ├── build_locales.py       # Genera las páginas traducidas
    ├── check_locales.py       # Valida lang/canonical/hreflang/JSON-LD
    ├── generate_sample.py     # Generador de imágenes PNG (stdlib puro)
    ├── generate_og.py         # Generador de la imagen OG (Pillow)
    ├── sample-photo.png       # Imagen de prueba reproducible
    ├── sample-photo-2.png     # Segunda imagen para probar lotes
    └── solid.png              # Imagen plana para probar el tamaño mínimo
```

---

## Pruebas

### Generar la imagen de prueba

```bash
cd kbfit
python tests/generate_sample.py tests/sample-photo.png
```

### Prueba manual en navegador

1. Abre `http://localhost:8000`.
2. Arrastra `tests/sample-photo.png`.
3. Configura 50 KB y pulsa Comprimir.
4. Verifica que el resultado diga **≈50 KB o menos**, conservando 1400×900 px.
5. Repite con 20 KB y con `?kb=50&w=400&h=514&crop=1` para comprobar que salga exactamente a 400×514 px.
6. Añade dos imágenes y comprueba **Descargar todo .zip**.
7. Abre la consola: no debe haber errores.

### Prueba programática desde la consola

La app expone `window.KBFitTest`:

```js
const file = /* un File obtenido de un input */;
const s = { targetBytes: 50 * 1024, minBytes: 0, maxW: 0, maxH: 0,
            format: "image/jpeg", stripMeta: true };
const out = await KBFitTest.compressOne({ file }, s);
console.log(out.blob.size, out.width, out.height, out.quality);
```

### Resultados obtenidos en las pruebas (navegador real)

| Caso | Entrada | Salida verificada |
|---|---|---|
| JPG estándar | 1.526.235 B, 1400×900 → 50 KB | 50.891 B, 1400×900 px, calidad 79 % (−97 %) |
| Límite estricto + portal | → 20 KB, `w=400&h=514&crop=1` | 400×514 px exactos, ≈18 KB |
| WebP | → 50 KB, formato WebP | `sample-photo-kbfit.webp`, 49 KB, 1400×900 px |
| Rango mínimo/máximo | imagen plana de 433 B → máx 100 KB, mín 50 KB | JPG de exactamente 51.200 B, visualmente correcto |
| Lote + ZIP | 2 imágenes, 50 KB c/u | ZIP válido (CRC OK) con 2 JPG de 50.891 B y cabecera `ffd8ff` |
| Consola | flujo completo | 0 errores |

**Bugs encontrados y corregidos durante las pruebas:**

1. `source` quedaba fuera de ámbito en la limpieza del bitmap → `ReferenceError`. `compressOne` se reescribió con `async/await` y `try/finally`.
2. `settings()` no devolvía `targetBytes` → objetivo `NaN` → la búsqueda degradaba la imagen a 32×20 px. Corregido.
3. `new Blob(Uint8Array)` convertía los bytes a texto decimal → ZIP inválido. Corregido a `new Blob([Uint8Array])`.
4. Fijar `w`/`h` conservaba la proporción y no daba las dimensiones exactas → se añadió la opción `crop` (recorte central).

---

## Monetización

El producto es client-side, así que **no se puede suspender el servicio por usuario** sin añadir backend. La estrategia realista es:

1. **Publicidad contextual (ingreso base).** Una vez haya tráfico orgánico, un bloque discreto de display (AdSense / Adsterra / Media.net) en el panel de resultados. El usuario ya está en un momento de "necesito esto ya"; el ARPPU es bajo pero el volumen de cola larga compensa.
2. **Licencia Pro de pago único (3–9 €).** Vendida vía Gumroad/Ko-fi/Payhip. "Pro" desbloquea: lotes sin el límite de la versión gratuita, presets guardados, tamaños personalizados ilimitados y una build sin publicidad. Es un sistema de confianza (honor system), suficiente para un micro-SaaS; si se quiere enforcement real, basta con una clave firmada localmente.
3. **White-label para reclutadores/consultorías (B2B).** Empresas que reciben cientos de CVs con fotos que no cumplen el formato pagan por una versión con su marca y un preset fijo (p. ej., siempre 400×514 a 50 KB). Aquí sí tiene sentido una licencia anual de 49–199 €.
4. **Tips / "invítame a un café".** Baja fricción, complemento de los anteriores.

**Lo que NO hacer:** suscripción mensual desde el día 1, o bloquear la compresión básica. El valor está en que sea gratuito, inmediato y privado; eso es lo que genera el tráfico que luego se monetiza.

---

## Cómo atraer a los primeros usuarios sin publicidad paga

### 1. SEO de cola larga (canal principal)

Crear páginas de destino por intención concreta. Cada página usa los parámetros de URL de KBFit para precargar la herramienta:

- `/comprimir-imagen-a-50kb` → `?kb=50`
- `/reducir-foto-a-20kb` → `?kb=20`
- `/foto-400x514-para-portal` → `?kb=50&w=400&h=514`
- `/comprimir-imagen-para-mms`, `/reducir-imagen-para-reddit`, `/foto-para-formulario-de-empleo`

Cada página con texto único (no duplicado): cuándo se usa el límite, cómo preparar la foto, errores comunes del portal y el tool embebido. Títulos y H1 con la consulta exacta. Esquema `HowTo` y `FAQPage`.

### 2. Responder donde ya está el problema

Buscar en Reddit/Stack Overflow/foros las preguntas del tipo *"photo too large for portal"* y responder con el método (búsqueda binaria) y, cuando sea relevante, enlazar la herramienta. Aportar primero el conocimiento; el enlace es secundario. Fuentes de la Fase 1 son hilos reales donde esto encaja de forma natural.

### 3. Contenido de demostración

Un vídeo corto (30–45 s) mostrando una foto de 4 MB rechazada por un portal → 50 KB aceptada. Existe ya un tutorial de YouTube sobre exactamente este tema, lo que confirma que el formato funciona; el diferencial es hacerlo **sin subir la foto**.

### 4. Directorios y lanzamiento

Product Hunt, AlternativeTo, tools directories (Toolify, Futurepedia), Hacker News "Show HN" con el enfoque de privacidad. No son tráfico masivo, pero dan los primeros backlinks y señales de confianza.

### 5. Bucle de retención

Guardar en `localStorage` el último tamaño usado y mostrar un enlace directo tipo `?kb=50` para volver. El usuario que vuelve es el que recomienda.

---

## Limitaciones y decisiones de diseño

- **Calidad máxima garantizada, no tamaño exacto al byte.** El resultado queda *por debajo* del límite y lo más cerca posible. Es lo correcto: un portal rechaza el exceso, no premia acercarse al byte.
- **El mínimo se logra con padding en JPG.** Se añaden bytes inertes después del EOI; los visores estándar lo ignoran. Herramientas muy estrictas podrían rechazar el archivo: es una opción, no el comportamiento por defecto. En WebP no se aplica.
- **GIF animados**: solo se conserva el primer fotograma.
- **Imágenes muy grandes**: el lienzo del navegador tiene límites; por encima de 20 MB se rechaza el archivo con un aviso implícito (no aparece en la lista).
- **Conservar EXIF puede incrementar el peso**: se descuenta el tamaño de los segmentos del objetivo antes de comprimir. Aun así, EXIF muy grande puede hacer que el resultado final supere mínimamente el límite.
- **Sin cuentas ni backend**: la monetización Pro es honorsystem; para enforcement real haría falta validación de licencia.

---

## Investigación y fuentes

La investigación completa (Fases 1–3, tabla de evaluación y decisión) está en **[RESEARCH.md](RESEARCH.md)**. Resumen:

- La demanda se verificó en 7+ fuentes independientes: hilos de Reddit donde la gente pide o intenta construir esta herramienta, un tutorial de YouTube específico para 20/50/100 KB, y productos micro-nicho ya posicionados.
- Se evaluaron tres oportunidades (tamaño exacto en KB / quitar EXIF / conversiones en lote). La elegida obtuvo 27/30 frente a 22/30 y 20/30.
- Se descartaron explícitamente blogs, dropshipping, agencias, facturación freelance y conversiones genéricas de archivos.

---

**Licencia:** MIT — úsalo, cámbialo y véndelo.
