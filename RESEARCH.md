# Investigación de oportunidades — KBFit

**Fecha:** 25 de noviembre de 2026
**Método:** búsqueda en fuentes públicas indexadas (Reddit, foros de software,Microsoft Community, YouTube y páginas de herramientas). Se buscaron patrones del tipo *"no encuentro una herramienta para…"*, *"is there a tool…"*, quejas repetidas y shows/tutoriales que existen porque alguien ya intenta resolver el problema.

> Nota metodológica: el HTML y el endpoint `.json` de Reddit devuelven 403/JS al ser consultados directamente desde este entorno, así que el cuerpo de los hilos se leyó mediante fragmentos indexados por el motor de búsqueda. Se citan las URLs exactas para que cualquier persona pueda verificarlas. **No se ha inventado demanda**: cada problema listado aparece en más de una fuente independiente.

---

## FASE 1 — Hallazgos con evidencia

### Problema A · Llegar a un tamaño exacto en KB (el elegido)

Es un problema de **intentar y fallar**: el tamaño final de un JPG no es predecible a partir del nivel de calidad, así que la gente repite pruebas manualmente o escribe scripts propios.

| Fuente | Evidencia |
|---|---|
| [r/learnpython — "Need to resize multiple images to a specific size in KB"](https://www.reddit.com/r/learnpython/comments/13opm8l/need_to_resize_multiple_images_to_a_specific_size) | "I have hundreds of images of different sizes… I need to resize them all to a specific size bracket (e.g. 10kb to 20kb)". Un comentario explica la causa real: con compresión con pérdida *"it's almost impossible to tell a priori how big the image is going to be"* y recomienda **iterar niveles de calidad hasta encontrar el tamaño**. Es exactamente la lógica implementada en KBFit. |
| [r/nus — foto para solicitud de pase de estudiante](https://www.reddit.com/r/nus/comments/1pib4wg/need_some_help_regarding_the_photo_requirements) | Requisito 400×514 px. El usuario prueba varios programas y a 150 KB el portal sigue rechazando la foto: *"I've tried many different softwares to resize my photo but even at 150KB the portal is rejecting it :("*. Muestra que el problema no es solo peso, sino **peso + dimensiones + validación del portal**. |
| [YouTube — "How to Reduce Photo Size to 20KB, 50KB or 100KB FREE Online (2026)"](https://www.youtube.com/watch?v=VFaXpH4XFm8) | Existe contenido específico explicando paso a paso cómo llegar a 20/50/100 KB. Los tutoriales son un indicador clásico de búsquedas recurrentes. El guion incluye: *"some forms need 50 KB and some need 100 KB. Use the same photo. Type the new number and download again."* |
| [r/essential — fotos demasiado grandes para MMS](https://www.reddit.com/r/essential/comments/8md0sn/mms_pictures_are_too_large_with_default_camera_app) | "each time I take a picture to send to someone over MMS it won't send because the image is too large… there should be a setting of some kind to limit image size." |
| [r/shrink_snap_imagetool — comprimir entre 20 y 50 KB](https://www.reddit.com/r/shrink_snap_imagetool/comments/1nbu6dc/how_to_compress_photo_between_20kb_to_50kb) | Herramienta dedicada *"para compresión de tamaño exacto"*. La existencia de varios productos micro-nicho confirma que hay tráfico dispuesto a pagar/atender este problema. |
| [r/software — cómo comprimir una imagen a 50 KB](https://www.reddit.com/r/software/comments/1newh42/how_to_compress_image_to_50kb_using_shrink_snap) | Usuario preguntando cómo hacerlo y pidiendo opiniones sobre la herramienta. |
| [r/IMadeThis — comprimir imágenes por debajo de 20/50/200 KB](https://www.reddit.com/r/IMadeThis/comments/1xlv0tl/how_to_compress_images_under_20_kb_50_kb_or_200) | Checklist: redimensionar a las dimensiones exigidas, usar JPG, ajustar calidad hasta dar con el tamaño. Procedimiento manual repetido. |
| [EzyZip — cómo reducir imagen para Reddit](https://www.ezyzip.com/articles/en/how-to-reduce-image-size-for-reddit) | Reddit limita a 20 MB; hay guías y herramientas específicas para ese límite. |

**Soluciones actuales y sus fallos:** las alternativas más visibles (iLovePDF, Smallpdf, Adobe, imizer, Shrink Snap, EzyZip)Obligan a subir el archivo a un servidor, ponen marca de agua o límite, o no garantizan el tamaño exacto — obligan a probar y descargar varias veces. El hilo de r/learnpython demuestra que la solución técnica correcta es iterar; KBFit la aplica en el navegador.

### Problema B · Quitar metadatos/EXIF antes de compartir

| Fuente | Evidencia |
|---|---|
| [r/privacy — "Any good tools for removing EXIF data from photos and videos?"](https://www.reddit.com/r/privacy/comments/rjo3dw/any_good_tools_for_removing_exif_data_from_photos) | "I'd like to find a tool that can quickly remove exif data from multiple photos or videos." |
| [r/FOSSPhotography — PrivMeta](https://www.reddit.com/r/FOSSPhotography/comments/1k7hd25/privmeta_a_free_opensource_exif_data_stripping) | Herramienta web open-source que elimina metadatos "directamente en tu navegador". Ya hay una solución respetable y gratuita. |
| [r/foss — "Best tool for stripping Metadata from Photos"](https://www.reddit.com/r/foss/comments/17inmk7/best_tool_for_stripping_metadata_from_photos) | Usuarios recomendando Metapho/ImagePipe con quejas de que no muestran todas las opciones. |

### Problema C · Unir imágenes y PDFs en lote, y renombrar

| Fuente | Evidencia |
|---|---|
| [Microsoft Community — convertir imágenes a PDF en lote en Windows 10](https://techcommunity.microsoft.com/discussions/windows10space/the-best-way-to-bulk-convert-images-to-pdf-file-on-windows-10/4523489) | Usuario sin software instalado, sin opción de conversión en el menú contextual, preguntando por una forma "free and simple". |
| [r/pdf — "I have multiple PDFs I need to combine into one file"](https://www.reddit.com/r/pdf/comments/1h1iai4/i_have_multiple_pdfs_i_need_to_combine_into_one) | Recomiendan combinepdf.com como alternativa a Acrobat. |
| [r/DataHoarder — eliminar duplicados y renombrar en lote](https://www.reddit.com/r/DataHoarder/comments/xig3p7/best_softwares_to_get_rid_of_duplicates_and) | "batch rename all photos to follow a specific structure". |
| [PDFsam](https://pdfsam.org) | Alternativa de escritorio gratuita y madura: baja la disposición a pagar. |

### Descartadas explícitamente

- Freelance invoicing / time tracking: hay dolor real ([r/Freelancers](https://www.reddit.com/r/Freelancers/comments/1nbrqdx/what_invoice_tools_do_you_guys_use), [r/EntrepreneurRideAlong](https://www.reddit.com/r/EntrepreneurRideAlong/comments/1n1owgc/excel_is_eating_my_productivity_alive_what_do)), pero exige backend, cuentas, facturación y es un mercado muy saturado (Wave, FreshBooks, Zoho, Invoice Ninja).
- Blogs, dropshipping, agencias y listas genéricas de ideas: excluidas por el brief.
- Conversiones de archivos en general: demanda altísima pero competencia extrema y baja diferenciación.

---

## FASE 2 — Evaluación de las 3 mejores (escala 1–5)

| Criterio | A. Tamaño exacto en KB | B. Quitar EXIF | C. Imágenes/PDF en lote |
|---|---|---|---|
| Evidencia de demanda | **5** — hilos en 7 fuentes + tutoriales + productos micro-nicho | 4 — varios hilos de privacy/FOSS | 4 — foros de Windows y PDF |
| Competencia (5 = poca) | 3 — muchos tools, pero imprecisos/con subida | 3 — PrivMeta ya es gratis y local | 2 — Adobe/iLovePDF/Smallpdf/PDFsam |
| Facilidad de desarrollo | **5** — Canvas + búsqueda binaria, sin dependencias | 4 — requiere parser de formatos | 3 — requiere generador de PDF |
| Coste de mantenimiento | **5** — sitio estático, 0 servidores | 5 — estático | 4 — estático, pero más superficie |
| Potencial de monetización | 4 — ads + licencia Pro + white-label | 3 — ads/banner, baja disposición a pagar | 3 — muy comoditizado |
| Tráfico orgánico | **5** — long-tail muy específico y medible | 3 — términos más amplios | 4 — alto volumen, mucha canibalización |
| **Total** | **27/30** | **22/30** | **20/30** |

---

## FASE 3 — Decisión

**Elegida: A — compresión de imágenes a un tamaño exacto en KB ("KBFit").**

Justificación:

1. **Es un problema con una solución técnica no trivial para el usuario.** El hilo de r/learnpython lo dice literalmente: no se puede predecir el peso a partir de la calidad, hay que iterar. Eso crea una razón real para usar una herramienta en vez de Photoshop o un slider.
2. **La evidencia es transversal**: estudiantes/visados, MMS, Reddit, marketplaces y formularios. No depende de un solo nicho.
3. **Encaja con hosting económico**: es un sitio estático; el trabajo lo hace el navegador del visitante. Cero APIs de pago, cero base de datos, coste marginal cercano a cero.
4. **Diferenciadores claros frente a la competencia**: sin subida (privacidad), tamaño objetivo real con búsqueda binaria, lote + ZIP, opción de rango mínimo/máximo, dimensiones máximas y conservación opcional de EXIF.
5. **SEO de cola larga muy accionable**: "comprimir imagen a 50 kb", "reducir foto a 20kb", "photo too large for portal" son consultas con intención de uso inmediato y se pueden cubrir con páginas de destino por tamaño/portal.

**Contraargumento considerado:** el espacio de compresores de imagen está concurrido. La respuesta no es competir por "comprimir imagen" (término genérico), sino por la **intención específica de cumplir un límite exacto**, donde los resultados actuales son peores y la privacidad es un argumento más fuerte que la marca.
