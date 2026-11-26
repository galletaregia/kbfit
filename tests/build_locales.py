"""Genera las versiones estáticas traducidas (en/, fr/, pt/) desde index.html.

Cada idioma es una página HTML completa con su propio <html lang>, título,
description, canonical, og:locale y JSON-LD traducido. Así los motores pueden
indexar el contenido real de cada idioma, no solo un cambio de texto por JS.

Uso:  python tests/build_locales.py
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'index.html')
DOMAIN = 'https://galletaregia.github.io/kbfit'

HEAD = {
    'en': {
        '<title>KBFit — Comprimir imágenes a 50 KB exactos (sin subirlas)</title>':
            '<title>KBFit — Compress images to exactly 50 KB (no uploads)</title>',
        'content="Comprime una foto a un tamaño exacto en KB (20, 50, 100…) sin subirla a ningún servidor. Ajusta calidad y dimensiones para portales y formularios. Gratis."':
            'content="Compress a photo to an exact size in KB (20, 50, 100…) without uploading it anywhere. Adjust quality and dimensions for forms and portals. Free. No signup."',
        'content="es_ES"': 'content="en_US"',
        '<link rel="canonical" href="https://galletaregia.github.io/kbfit/">':
            '<link rel="canonical" href="https://galletaregia.github.io/kbfit/en/">',
        'property="og:url" content="https://galletaregia.github.io/kbfit/"':
            'property="og:url" content="https://galletaregia.github.io/kbfit/en/"',
        'property="og:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'property="og:title" content="KBFit — The photo is 4 MB, the form asks for 50 KB"',
        'property="og:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'property="og:description" content="Compress images to an exact KB size in your browser, no signup and no uploads."',
        'property="og:image:alt" content="KBFit: de una foto de 4 MB a un archivo de 50 KB sin salir del navegador"':
            'property="og:image:alt" content="KBFit: from a 4 MB photo to a 50 KB file without leaving the browser"',
        'name="twitter:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'name="twitter:title" content="KBFit — The photo is 4 MB, the form asks for 50 KB"',
        'name="twitter:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'name="twitter:description" content="Compress images to an exact KB size in your browser, no signup and no uploads."',
        'name="twitter:image:alt" content="Comparativa antes y después: 4 MB a 50 KB"':
            'name="twitter:image:alt" content="Before and after: 4 MB down to 50 KB"',
    },
    'fr': {
        '<title>KBFit — Comprimir imágenes a 50 KB exactos (sin subirlas)</title>':
            '<title>KBFit — Compresser des images à 50 Ko (sans envoi)</title>',
        'content="Comprime una foto a un tamaño exacto en KB (20, 50, 100…) sin subirla a ningún servidor. Ajusta calidad y dimensiones para portales y formularios. Gratis."':
            'content="Compressez une photo à une taille exacte en Ko (20, 50, 100…) sans l’envoyer sur un serveur. Ajustez qualité et dimensions pour les formulaires. Gratuit."',
        'content="es_ES"': 'content="fr_FR"',
        '<link rel="canonical" href="https://galletaregia.github.io/kbfit/">':
            '<link rel="canonical" href="https://galletaregia.github.io/kbfit/fr/">',
        'property="og:url" content="https://galletaregia.github.io/kbfit/"':
            'property="og:url" content="https://galletaregia.github.io/kbfit/fr/"',
        'property="og:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'property="og:title" content="KBFit — La photo pèse 4 Mo, le formulaire demande 50 Ko"',
        'property="og:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'property="og:description" content="Compressez des images à une taille exacte en Ko dans votre navigateur, sans compte ni envoi."',
        'property="og:image:alt" content="KBFit: de una foto de 4 MB a un archivo de 50 KB sin salir del navegador"':
            'property="og:image:alt" content="KBFit : d’une photo de 4 Mo à un fichier de 50 Ko sans quitter le navigateur"',
        'name="twitter:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'name="twitter:title" content="KBFit — La photo pèse 4 Mo, le formulaire demande 50 Ko"',
        'name="twitter:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'name="twitter:description" content="Compressez des images à une taille exacte en Ko dans votre navigateur, sans compte ni envoi."',
        'name="twitter:image:alt" content="Comparativa antes y después: 4 MB a 50 KB"':
            'name="twitter:image:alt" content="Avant et après : 4 Mo réduits à 50 Ko"',
    },
    'pt': {
        '<title>KBFit — Comprimir imágenes a 50 KB exactos (sin subirlas)</title>':
            '<title>KBFit — Comprimir imagens para exatamente 50 KB (sem envio)</title>',
        'content="Comprime una foto a un tamaño exacto en KB (20, 50, 100…) sin subirla a ningún servidor. Ajusta calidad y dimensiones para portales y formularios. Gratis."':
            'content="Comprima uma foto para um tamanho exato em KB (20, 50, 100…) sem enviá-la a nenhum servidor. Ajuste qualidade e dimensões para formulários e portais. Grátis."',
        'content="es_ES"': 'content="pt_BR"',
        '<link rel="canonical" href="https://galletaregia.github.io/kbfit/">':
            '<link rel="canonical" href="https://galletaregia.github.io/kbfit/pt/">',
        'property="og:url" content="https://galletaregia.github.io/kbfit/"':
            'property="og:url" content="https://galletaregia.github.io/kbfit/pt/"',
        'property="og:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'property="og:title" content="KBFit — A foto pesa 4 MB, o formulário pede 50 KB"',
        'property="og:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'property="og:description" content="Comprima imagens para um tamanho exato em KB no navegador, sem cadastro nem envio."',
        'property="og:image:alt" content="KBFit: de una foto de 4 MB a un archivo de 50 KB sin salir del navegador"':
            'property="og:image:alt" content="KBFit: de uma foto de 4 MB para um arquivo de 50 KB sem sair do navegador"',
        'name="twitter:title" content="KBFit — La foto pesa 4 MB, el formulario pide 50 KB"':
            'name="twitter:title" content="KBFit — A foto pesa 4 MB, o formulário pede 50 KB"',
        'name="twitter:description" content="Comprime imágenes a un tamaño exacto en KB, en tu navegador, sin registro ni subidas."':
            'name="twitter:description" content="Comprima imagens para um tamanho exato em KB no navegador, sem cadastro nem envio."',
        'name="twitter:image:alt" content="Comparativa antes y después: 4 MB a 50 KB"':
            'name="twitter:image:alt" content="Antes e depois: de 4 MB para 50 KB"',
    },
}

TEXT = {
    'en': {
        '<html lang="es">': '<html lang="en">',
        'Herramienta 01 — Compresión': 'Tool 01 — Compression',
        'La foto pesa 4 MB.<br>El formulario pide <em>50 KB.</em>': 'The photo is 4 MB.<br>The form asks for <em>50 KB.</em>',
        'Ajustar la calidad a ojo no sirve: dos fotos del mismo peso se comprimen de forma distinta.': 'Guessing the quality does not work: two photos of the same weight compress very differently.',
        'KBFit prueba valores hasta encontrar el mayor archivo que el portal sí acepta.': 'KBFit tries values until it finds the largest file the portal will actually accept.',
        '<strong>Qué es KBFit:</strong> un compresor de imágenes que reduce una foto a un tamaño': '<strong>What KBFit is:</strong> a web image compressor that reduces a photo to an exact',
        'máximo exacto en kilobytes ajustando la calidad y la resolución automáticamente,': 'maximum size in kilobytes by adjusting quality and resolution automatically,',
        'sin enviar el archivo a ningún servidor.': 'without sending the file to any server.',
        'Tamaño exacto en KB': 'Exact KB size',
        'Todo en tu equipo': 'Everything on your device',
        'Lote y descarga única': 'Batch and one single download',
        'aria-label="Ejemplo de antes y después"': 'aria-label="Before and after example"',
        'Fig. 1 — Caso típico': 'Fig. 1 — Typical case',
        'Portal · 50 KB': 'Portal · 50 KB',
        'Antes': 'Before',
        'Después': 'After',
        '4,0 MB': '4.0 MB',
        'Resolución': 'Resolution',
        'Formato': 'Format',
        'Privacidad': 'Privacy',
        'JPG · sin marca': 'JPG · no watermark',
        '0 archivos enviados': '0 files uploaded',
        'Mismo encuadre. Menos peso.': 'Same framing. Less weight.',
        'Herramienta para comprimir imágenes a un tamaño exacto en KB': 'Tool for compressing images to an exact size in KB',
        '<h2>Imágenes</h2>': '<h2>Images</h2>',
        '0 archivos': '0 files',
        'aria-label="Arrastra imágenes o pulsa para seleccionarlas"': 'aria-label="Drag images here or click to browse"',
        'aria-label="Seleccionar imágenes"': 'aria-label="Select images"',
        'Arrastra las imágenes aquí o <span class="inline-link">búscalas</span>': 'Drag your images here or <span class="inline-link">browse</span>',
        'JPG, PNG o WebP · máx. 20 MB por archivo': 'JPG, PNG or WebP · max. 20 MB per file',
        '<h2>Objetivo</h2>': '<h2>Target</h2>',
        'Máximo <span class="unit">KB</span>': 'Maximum <span class="unit">KB</span>',
        'Mínimo <span class="optional">opcional</span>': 'Minimum <span class="optional">optional</span>',
        'aria-label="Tamaños habituales"': 'aria-label="Common sizes"',
        'Objetivo: 50 KB (51.200 bytes) por imagen.': 'Target: 50 KB (51,200 bytes) per image.',
        'Opciones avanzadas': 'Advanced options',
        'Ancho máx. <span class="unit">px</span>': 'Max width <span class="unit">px</span>',
        'Alto máx. <span class="unit">px</span>': 'Max height <span class="unit">px</span>',
        'placeholder="Sin límite"': 'placeholder="No limit"',
        'Formato de salida': 'Output format',
        'JPG — universal': 'JPG — universal',
        'WebP — con transparencia': 'WebP — keeps transparency',
        'Tratamiento': 'Processing',
        'Quitar metadatos EXIF': 'Strip EXIF metadata',
        'Recortar a dimensiones exactas': 'Crop to exact dimensions',
        'Comprimir imágenes': 'Compress images',
        'aria-label="Progreso de la compresión"': 'aria-label="Compression progress"',
        'Preparando…': 'Getting ready…',
        'Los archivos no salen del navegador. Puedes desconectar internet.': 'Files never leave your browser. You can disconnect from the internet.',
        '<h2>Resultados</h2>': '<h2>Results</h2>',
        'Descargar todo .zip': 'Download all .zip',
        'Sin resultados todavía': 'No results yet',
        'Añade imágenes y pulsa comprimir. Aquí aparecerán el antes y el después de cada archivo.': 'Add images and press compress. The before and after of each file will appear here.',
        'aria-label="Imágenes comprimidas"': 'aria-label="Compressed images"',
        'El método': 'The method',
        'No adivinamos la calidad. La buscamos.': 'We do not guess the quality. We search for it.',
        'Un JPG de 100 KB y otro de 100 KB pueden necesitar calidades muy distintas. Por eso cada imagen se resuelve por separado.': 'Two 100 KB JPGs may need very different quality settings. That is why each image is processed on its own.',
        'Fijas el límite': 'Set the limit',
        'Los KB que exige el formulario, o un preset.': 'The KB the form requires, or a preset.',
        'Probamos por mitades': 'We search by halves',
        'Buscamos el mayor nivel de calidad que cabe. Si no cabe, bajamos resolución.': 'We find the highest quality that fits. If it does not, we lower the resolution bit by bit.',
        'Descargas': 'Download',
        'El archivo más grande posible por debajo del límite. Sin marcas de agua.': 'The largest file possible under the limit. No watermarks.',
        'Compresión manual frente a KBFit': 'Manual compression versus KBFit',
        'Comparativa entre ajustar la imagen a mano y usar KBFit': 'Comparison between adjusting an image by hand and using KBFit',
        'Criterio': 'Criterion',
        'Ajustar a mano': 'By hand',
        'Nivel de calidad': 'Quality level',
        'Pruebas repetidas hasta dar con el peso': 'Repeated trials until the weight is right',
        'Búsqueda por mitades automática': 'Automatic binary search',
        'Depende del programa o web usada': 'Depends on the program or website used',
        'El archivo no sale del navegador': 'The file never leaves your browser',
        'Varias imágenes': 'Multiple images',
        'Una por una': 'One by one',
        'Lote y descarga en ZIP': 'Batch and ZIP download',
        'Preguntas frecuentes': 'Frequently asked questions',
        'Lo que falla en otros compresores': 'What other compressors get wrong',
        '¿Por qué no bajar la calidad al 50 % y ya?': 'Why not just set the quality to 50%?',
        'Porque dos fotos del mismo peso pueden comprimirse de forma muy distinta: una con mucho detalle pesa bastante más que otra de color plano a la misma calidad. Hay que probar cada archivo, y eso es lo que hace KBFit automáticamente.': 'Because two photos of the same weight can compress very differently: one with a lot of detail weighs much more than a flat-colour one at the same quality. Each file needs testing, and that is exactly what KBFit does automatically.',
        '¿Se suben mis fotos a algún servidor?': 'Are my photos uploaded to a server?',
        'No. Todo ocurre en tu navegador con la API Canvas. Carga la página, desconecta internet y sigue funcionando.': 'No. Everything happens in your browser with the Canvas API. Load the page, disconnect from the internet and it keeps working.',
        '¿Se pierden las dimensiones?': 'Do the dimensions change?',
        'No por defecto: se conservan los píxeles y solo cambia la compresión. Si aun así no cabe, se reduce la resolución poco a poco. Puedes fijar un máximo en opciones avanzadas.': 'Not by default: pixels are preserved and only compression changes. If it still does not fit, the resolution is reduced bit by bit. You can set a maximum in advanced options.',
        '¿JPG o WebP?': 'JPG or WebP?',
        'JPG lo acepta casi cualquier portal. WebP conserva la transparencia y pesa menos, pero algunos formularios antiguos no lo admiten. La codificación WebP tarda un poco más.': 'Almost every portal accepts JPG. WebP keeps transparency and weighs less, but some older forms do not support it. WebP encoding takes a little longer.',
        '¿Y si el portal pide un rango de KB?': 'What if the portal asks for a KB range?',
        'Escribe también el mínimo. Si el resultado queda corto, se rellena de forma segura hasta alcanzarlo (solo en JPG).': 'Enter the minimum as well. If the result falls short, it is safely padded up to that size (JPG only).',
        'Atajos': 'Shortcuts',
        'Abren la herramienta con el tamaño ya puesto:': 'Open the tool with the size already set:',
        'Comprimir a 20 KB': 'Compress to 20 KB',
        'Comprimir a 50 KB': 'Compress to 50 KB',
        'Comprimir a 100 KB': 'Compress to 100 KB',
        'Comprimir a 200 KB': 'Compress to 200 KB',
        'Foto 400 × 514 ': '400 × 514 photo ',
        'Foto cuadrada 600 × 600 ': 'Square 600 × 600 photo ',
        'Una herramienta pequeña para un problema molesto.': 'A small tool for an annoying problem.',
        'Sin cuentas · Sin rastreadores · Sin subidas': 'No accounts · No trackers · No uploads',
        'Saltar al contenido principal': 'Skip to main content',
        '>Herramienta</a>': '>Tool</a>',
        '>Método</a>': '>Method</a>',
        '>Preguntas</a>': '>Questions</a>',
        'Sin subidas <span class="stamp-dot"': 'No uploads <span class="stamp-dot"',
        'Herramienta web que reduce imágenes a un tamaño máximo exacto en kilobytes, ajustando calidad y resolución automáticamente, sin enviar los archivos a ningún servidor.': 'Web tool that reduces images to an exact maximum size in kilobytes, adjusting quality and resolution automatically, without sending files to any server.',
        'Compresor de imágenes a tamaño exacto en KB': 'Exact-KB image compressor',
        'Compresión de imágenes': 'Image compression',
        'Cualquiera (navegador web)': 'Any (web browser)',
        'Requiere JavaScript y HTML5 Canvas': 'Requires JavaScript and HTML5 Canvas',
        'Compresión a una medida exacta en KB': 'Compression to an exact KB size',
        'Procesamiento local en el navegador sin subidas': 'Local in-browser processing with no uploads',
        'Lote de imágenes y descarga en ZIP': 'Batch images and ZIP download',
        'Límites de ancho y alto en píxeles con recorte opcional': 'Pixel width and height limits with optional cropping',
        'Salida JPG o WebP': 'JPG or WebP output',
        'Cómo comprimir una imagen a un tamaño exacto en KB': 'How to compress an image to an exact size in KB',
        'Método para reducir una foto al límite de peso que exige un formulario sin perder el encuadre ni subir el archivo a un servidor.': 'Method to reduce a photo to the size limit required by a form without losing the framing or uploading the file to a server.',
        'Un navegador web': 'A web browser',
        'Una imagen JPG, PNG o WebP': 'A JPG, PNG or WebP image',
        'Escribe los KB que exige el formulario, o elige uno de los presets de 20, 50, 100, 200 o 500 KB.': 'Enter the KB required by the form, or choose one of the 20, 50, 100, 200 or 500 KB presets.',
        'La herramienta busca el mayor nivel de calidad que cabe en ese peso. Si no cabe, reduce la resolución poco a poco.': 'The tool finds the highest quality that fits that weight. If it does not fit, it lowers the resolution bit by bit.',
        'Obtienes el archivo más grande posible por debajo del límite, sin marcas de agua y sin subir la imagen a ningún servidor.': 'You get the largest file possible under the limit, with no watermarks and without uploading the image to any server.',
    },
    'fr': {
        '<html lang="es">': '<html lang="fr">',
        'Herramienta 01 — Compresión': 'Outil 01 — Compression',
        'La foto pesa 4 MB.<br>El formulario pide <em>50 KB.</em>': 'La photo pèse 4 Mo.<br>Le formulaire demande <em>50 Ko.</em>',
        'Ajustar la calidad a ojo no sirve: dos fotos del mismo peso se comprimen de forma distinta.': 'Deviner la qualité ne fonctionne pas : deux photos du même poids se compressent très différemment.',
        'KBFit prueba valores hasta encontrar el mayor archivo que el portal sí acepta.': 'KBFit essaie plusieurs valeurs jusqu’à trouver le fichier le plus volumineux accepté par le portail.',
        '<strong>Qué es KBFit:</strong> un compresor de imágenes que reduce una foto a un tamaño': '<strong>Qu’est-ce que KBFit :</strong> un compresseur d’images qui réduit une photo à une taille',
        'máximo exacto en kilobytes ajustando la calidad y la resolución automáticamente,': 'maximale exacte en kilo-octets en ajustant automatiquement la qualité et la résolution,',
        'sin enviar el archivo a ningún servidor.': 'sans envoyer le fichier sur un serveur.',
        'Tamaño exacto en KB': 'Taille exacte en Ko',
        'Todo en tu equipo': 'Tout reste sur votre appareil',
        'Lote y descarga única': 'Lot et téléchargement unique',
        'aria-label="Ejemplo de antes y después"': 'aria-label="Exemple avant et après"',
        'Fig. 1 — Caso típico': 'Fig. 1 — Cas typique',
        'Portal · 50 KB': 'Portail · 50 Ko',
        'Antes': 'Avant',
        'Después': 'Après',
        '4,0 MB': '4,0 Mo',
        'Resolución': 'Résolution',
        'Formato': 'Format',
        'Privacidad': 'Confidentialité',
        'JPG · sin marca': 'JPG · sans filigrane',
        '0 archivos enviados': '0 fichier envoyé',
        'Mismo encuadre. Menos peso.': 'Même cadrage. Moins de poids.',
        'Herramienta para comprimir imágenes a un tamaño exacto en KB': 'Outil pour compresser des images à une taille exacte en Ko',
        '<h2>Imágenes</h2>': '<h2>Images</h2>',
        '0 archivos': '0 fichier',
        'aria-label="Arrastra imágenes o pulsa para seleccionarlas"': 'aria-label="Glissez des images ici ou cliquez pour les choisir"',
        'aria-label="Seleccionar imágenes"': 'aria-label="Choisir des images"',
        'Arrastra las imágenes aquí o <span class="inline-link">búscalas</span>': 'Glissez vos images ici ou <span class="inline-link">parcourez</span>',
        'JPG, PNG o WebP · máx. 20 MB por archivo': 'JPG, PNG ou WebP · max. 20 Mo par fichier',
        '<h2>Objetivo</h2>': '<h2>Objectif</h2>',
        'Máximo <span class="unit">KB</span>': 'Maximum <span class="unit">Ko</span>',
        'Mínimo <span class="optional">opcional</span>': 'Minimum <span class="optional">facultatif</span>',
        'aria-label="Tamaños habituales"': 'aria-label="Tailles courantes"',
        'Objetivo: 50 KB (51.200 bytes) por imagen.': 'Objectif : 50 Ko (51 200 octets) par image.',
        'Opciones avanzadas': 'Options avancées',
        'Ancho máx. <span class="unit">px</span>': 'Largeur max. <span class="unit">px</span>',
        'Alto máx. <span class="unit">px</span>': 'Hauteur max. <span class="unit">px</span>',
        'placeholder="Sin límite"': 'placeholder="Sans limite"',
        'Formato de salida': 'Format de sortie',
        'JPG — universal': 'JPG — universel',
        'WebP — con transparencia': 'WebP — garde la transparence',
        'Tratamiento': 'Traitement',
        'Quitar metadatos EXIF': 'Supprimer les métadonnées EXIF',
        'Recortar a dimensiones exactas': 'Recadrer aux dimensions exactes',
        'Comprimir imágenes': 'Compresser les images',
        'aria-label="Progreso de la compresión"': 'aria-label="Progression de la compression"',
        'Preparando…': 'Préparation…',
        'Los archivos no salen del navegador. Puedes desconectar internet.': 'Les fichiers ne quittent jamais votre navigateur. Vous pouvez couper internet.',
        '<h2>Resultados</h2>': '<h2>Résultats</h2>',
        'Descargar todo .zip': 'Tout télécharger .zip',
        'Sin resultados todavía': 'Aucun résultat pour l’instant',
        'Añade imágenes y pulsa comprimir. Aquí aparecerán el antes y el después de cada archivo.': 'Ajoutez des images et cliquez sur compresser. L’avant et l’après de chaque fichier apparaîtront ici.',
        'aria-label="Imágenes comprimidas"': 'aria-label="Images compressées"',
        'El método': 'La méthode',
        'No adivinamos la calidad. La buscamos.': 'On ne devine pas la qualité. On la cherche.',
        'Un JPG de 100 KB y otro de 100 KB pueden necesitar calidades muy distintas. Por eso cada imagen se resuelve por separado.': 'Deux JPG de 100 Ko peuvent nécessiter des qualités très différentes. Chaque image est donc traitée séparément.',
        'Fijas el límite': 'Fixez la limite',
        'Los KB que exige el formulario, o un preset.': 'Les Ko demandés par le formulaire, ou un préréglage.',
        'Probamos por mitades': 'Recherche par moitiés',
        'Buscamos el mayor nivel de calidad que cabe. Si no cabe, bajamos resolución.': 'On cherche la qualité maximale qui tient. Sinon, on réduit la résolution petit à petit.',
        'Descargas': 'Téléchargez',
        'El archivo más grande posible por debajo del límite. Sin marcas de agua.': 'Le fichier le plus volumineux possible sous la limite, sans filigrane.',
        'Compresión manual frente a KBFit': 'Compression manuelle contre KBFit',
        'Comparativa entre ajustar la imagen a mano y usar KBFit': 'Comparaison entre ajuster l’image à la main et utiliser KBFit',
        'Criterio': 'Critère',
        'Ajustar a mano': 'À la main',
        'Nivel de calidad': 'Niveau de qualité',
        'Pruebas repetidas hasta dar con el peso': 'Essais répétés jusqu’au bon poids',
        'Búsqueda por mitades automática': 'Recherche binaire automatique',
        'Depende del programa o web usada': 'Dépend du logiciel ou du site utilisé',
        'El archivo no sale del navegador': 'Le fichier ne quitte pas le navigateur',
        'Varias imágenes': 'Plusieurs images',
        'Una por una': 'Une par une',
        'Lote y descarga en ZIP': 'Lot et téléchargement ZIP',
        'Preguntas frecuentes': 'Questions fréquentes',
        'Lo que falla en otros compresores': 'Ce qui ne va pas chez les autres compresseurs',
        '¿Por qué no bajar la calidad al 50 % y ya?': 'Pourquoi ne pas simplement mettre la qualité à 50 % ?',
        'Porque dos fotos del mismo peso pueden comprimirse de forma muy distinta: una con mucho detalle pesa bastante más que otra de color plano a la misma calidad. Hay que probar cada archivo, y eso es lo que hace KBFit automáticamente.': 'Parce que deux photos du même poids se compressent très différemment : une image très détaillée pèse beaucoup plus qu’une image à plat à qualité égale. Chaque fichier doit être testé, c’est ce que fait KBFit automatiquement.',
        '¿Se suben mis fotos a algún servidor?': 'Mes photos sont-elles envoyées à un serveur ?',
        'No. Todo ocurre en tu navegador con la API Canvas. Carga la página, desconecta internet y sigue funcionando.': 'Non. Tout se passe dans votre navigateur avec l’API Canvas. Chargez la page, coupez internet et cela fonctionne toujours.',
        '¿Se pierden las dimensiones?': 'Les dimensions changent-elles ?',
        'No por defecto: se conservan los píxeles y solo cambia la compresión. Si aun así no cabe, se reduce la resolución poco a poco. Puedes fijar un máximo en opciones avanzadas.': 'Non par défaut : les pixels sont conservés et seule la compression change. Si cela ne suffit pas, la résolution diminue progressivement. Vous pouvez définir un maximum dans les options avancées.',
        '¿JPG o WebP?': 'JPG ou WebP ?',
        'JPG lo acepta casi cualquier portal. WebP conserva la transparencia y pesa menos, pero algunos formularios antiguos no lo admiten. La codificación WebP tarda un poco más.': 'Le JPG est accepté par presque tous les portails. Le WebP garde la transparence et pèse moins, mais certains anciens formulaires ne le gèrent pas. L’encodage WebP prend un peu plus de temps.',
        '¿Y si el portal pide un rango de KB?': 'Et si le portail demande une plage de Ko ?',
        'Escribe también el mínimo. Si el resultado queda corto, se rellena de forma segura hasta alcanzarlo (solo en JPG).': 'Indiquez aussi le minimum. Si le résultat est trop petit, il est complété en toute sécurité (JPG uniquement).',
        'Atajos': 'Raccourcis',
        'Abren la herramienta con el tamaño ya puesto:': 'Ouvrent l’outil avec la taille déjà définie :',
        'Comprimir a 20 KB': 'Compresser à 20 Ko',
        'Comprimir a 50 KB': 'Compresser à 50 Ko',
        'Comprimir a 100 KB': 'Compresser à 100 Ko',
        'Comprimir a 200 KB': 'Compresser à 200 Ko',
        'Foto 400 × 514 ': 'Photo 400 × 514 ',
        'Foto cuadrada 600 × 600 ': 'Photo carrée 600 × 600 ',
        'Una herramienta pequeña para un problema molesto.': 'Un petit outil pour un problème agaçant.',
        'Sin cuentas · Sin rastreadores · Sin subidas': 'Sans compte · Sans traceur · Sans envoi',
        'Saltar al contenido principal': 'Aller au contenu principal',
        '>Herramienta</a>': '>Outil</a>',
        '>Método</a>': '>Méthode</a>',
        '>Preguntas</a>': '>Questions</a>',
        'Sin subidas <span class="stamp-dot"': 'Sans envoi <span class="stamp-dot"',
        'Herramienta web que reduce imágenes a un tamaño máximo exacto en kilobytes, ajustando calidad y resolución automáticamente, sin enviar los archivos a ningún servidor.': 'Outil web qui réduit les images à une taille maximale exacte en kilo-octets, en ajustant automatiquement la qualité et la résolution, sans envoyer les fichiers sur un serveur.',
        'Compresor de imágenes a tamaño exacto en KB': 'Compresseur d’images à taille exacte en Ko',
        'Compresión de imágenes': 'Compression d’images',
        'Cualquiera (navegador web)': 'Tout (navigateur web)',
        'Requiere JavaScript y HTML5 Canvas': 'Nécessite JavaScript et HTML5 Canvas',
        'Compresión a una medida exacta en KB': 'Compression à une taille exacte en Ko',
        'Procesamiento local en el navegador sin subidas': 'Traitement local dans le navigateur, sans envoi',
        'Lote de imágenes y descarga en ZIP': 'Lot d’images et téléchargement ZIP',
        'Límites de ancho y alto en píxeles con recorte opcional': 'Limites de largeur et hauteur en pixels avec recadrage optionnel',
        'Salida JPG o WebP': 'Sortie JPG ou WebP',
        'Cómo comprimir una imagen a un tamaño exacto en KB': 'Compresser une image à une taille exacte en Ko',
        'Método para reducir una foto al límite de peso que exige un formulario sin perder el encuadre ni subir el archivo a un servidor.': 'Méthode pour réduire une photo à la limite de poids exigée par un formulaire sans perdre le cadrage ni envoyer le fichier sur un serveur.',
        'Un navegador web': 'Un navigateur web',
        'Una imagen JPG, PNG o WebP': 'Une image JPG, PNG ou WebP',
        'Escribe los KB que exige el formulario, o elige uno de los presets de 20, 50, 100, 200 o 500 KB.': 'Indiquez les Ko demandés par le formulaire, ou choisissez un préréglage 20, 50, 100, 200 ou 500 Ko.',
        'La herramienta busca el mayor nivel de calidad que cabe en ese peso. Si no cabe, reduce la resolución poco a poco.': 'L’outil cherche la qualité maximale qui tient dans ce poids. Sinon, il réduit progressivement la résolution.',
        'Obtienes el archivo más grande posible por debajo del límite, sin marcas de agua y sin subir la imagen a ningún servidor.': 'Vous obtenez le fichier le plus volumineux possible sous la limite, sans filigrane et sans envoyer l’image sur un serveur.',
    },
    'pt': {
        '<html lang="es">': '<html lang="pt">',
        'Herramienta 01 — Compresión': 'Ferramenta 01 — Compressão',
        'La foto pesa 4 MB.<br>El formulario pide <em>50 KB.</em>': 'A foto pesa 4 MB.<br>O formulário pede <em>50 KB.</em>',
        'Ajustar la calidad a ojo no sirve: dos fotos del mismo peso se comprimen de forma distinta.': 'Adivinhar a qualidade não funciona: duas fotos do mesmo peso comprimem-se de forma muito distinta.',
        'KBFit prueba valores hasta encontrar el mayor archivo que el portal sí acepta.': 'A KBFit testa valores até encontrar o maior arquivo que o portal realmente aceita.',
        '<strong>Qué es KBFit:</strong> un compresor de imágenes que reduce una foto a un tamaño': '<strong>O que é a KBFit:</strong> um compressor de imagens que reduz uma foto a um tamanho',
        'máximo exacto en kilobytes ajustando la calidad y la resolución automáticamente,': 'máximo exato em quilobytes, ajustando qualidade e resolução automaticamente,',
        'sin enviar el archivo a ningún servidor.': 'sem enviar o arquivo a nenhum servidor.',
        'Tamaño exacto en KB': 'Tamanho exato em KB',
        'Todo en tu equipo': 'Tudo no seu dispositivo',
        'Lote y descarga única': 'Lote e download único',
        'aria-label="Ejemplo de antes y después"': 'aria-label="Exemplo de antes e depois"',
        'Fig. 1 — Caso típico': 'Fig. 1 — Caso típico',
        'Portal · 50 KB': 'Portal · 50 KB',
        'Antes': 'Antes',
        'Después': 'Depois',
        '4,0 MB': '4,0 MB',
        'Resolución': 'Resolução',
        'Formato': 'Formato',
        'Privacidad': 'Privacidade',
        'JPG · sin marca': 'JPG · sem marca',
        '0 archivos enviados': '0 arquivos enviados',
        'Mismo encuadre. Menos peso.': 'Mesmo enquadramento. Menos peso.',
        'Herramienta para comprimir imágenes a un tamaño exacto en KB': 'Ferramenta para comprimir imagens a um tamanho exato em KB',
        '<h2>Imágenes</h2>': '<h2>Imagens</h2>',
        '0 archivos': '0 arquivos',
        'aria-label="Arrastra imágenes o pulsa para seleccionarlas"': 'aria-label="Arraste imagens ou clique para selecioná-las"',
        'aria-label="Seleccionar imágenes"': 'aria-label="Selecionar imagens"',
        'Arrastra las imágenes aquí o <span class="inline-link">búscalas</span>': 'Arraste suas imagens aqui ou <span class="inline-link">procure</span>',
        'JPG, PNG o WebP · máx. 20 MB por archivo': 'JPG, PNG ou WebP · máx. 20 MB por arquivo',
        '<h2>Objetivo</h2>': '<h2>Alvo</h2>',
        'Máximo <span class="unit">KB</span>': 'Máximo <span class="unit">KB</span>',
        'Mínimo <span class="optional">opcional</span>': 'Mínimo <span class="optional">opcional</span>',
        'aria-label="Tamaños habituales"': 'aria-label="Tamanhos habituais"',
        'Objetivo: 50 KB (51.200 bytes) por imagen.': 'Alvo: 50 KB (51.200 bytes) por imagem.',
        'Opciones avanzadas': 'Opções avançadas',
        'Ancho máx. <span class="unit">px</span>': 'Largura máx. <span class="unit">px</span>',
        'Alto máx. <span class="unit">px</span>': 'Altura máx. <span class="unit">px</span>',
        'placeholder="Sin límite"': 'placeholder="Sem limite"',
        'Formato de salida': 'Formato de saída',
        'JPG — universal': 'JPG — universal',
        'WebP — con transparencia': 'WebP — mantém transparência',
        'Tratamiento': 'Tratamento',
        'Quitar metadatos EXIF': 'Remover metadados EXIF',
        'Recortar a dimensiones exactas': 'Recortar para dimensões exatas',
        'Comprimir imágenes': 'Comprimir imagens',
        'aria-label="Progreso de la compresión"': 'aria-label="Progresso da compressão"',
        'Preparando…': 'Preparando…',
        'Los archivos no salen del navegador. Puedes desconectar internet.': 'Os arquivos nunca saem do navegador. Você pode desconectar a internet.',
        '<h2>Resultados</h2>': '<h2>Resultados</h2>',
        'Descargar todo .zip': 'Baixar tudo .zip',
        'Sin resultados todavía': 'Ainda não há resultados',
        'Añade imágenes y pulsa comprimir. Aquí aparecerán el antes y el después de cada archivo.': 'Adicione imagens e clique em comprimir. O antes e depois de cada arquivo aparecerão aqui.',
        'aria-label="Imágenes comprimidas"': 'aria-label="Imagens comprimidas"',
        'El método': 'O método',
        'No adivinamos la calidad. La buscamos.': 'Não adivinhamos a qualidade. Buscamos.',
        'Un JPG de 100 KB y otro de 100 KB pueden necesitar calidades muy distintas. Por eso cada imagen se resuelve por separado.': 'Dois JPG de 100 KB podem precisar de qualidades muito distintas. Por isso cada imagem é processada separadamente.',
        'Fijas el límite': 'Defina o limite',
        'Los KB que exige el formulario, o un preset.': 'Os KB exigidos pelo formulário, ou um preset.',
        'Probamos por mitades': 'Buscamos por metades',
        'Buscamos el mayor nivel de calidad que cabe. Si no cabe, bajamos resolución.': 'Encontramos a maior qualidade que cabe. Se não couber, reduzimos a resolução aos poucos.',
        'Descargas': 'Baixe',
        'El archivo más grande posible por debajo del límite. Sin marcas de agua.': 'O maior arquivo possível abaixo do limite. Sem marcas d’água.',
        'Compresión manual frente a KBFit': 'Compressão manual versus KBFit',
        'Comparativa entre ajustar la imagen a mano y usar KBFit': 'Comparação entre ajustar a imagem manualmente e usar a KBFit',
        'Criterio': 'Critério',
        'Ajustar a mano': 'Manualmente',
        'Nivel de calidad': 'Nível de qualidade',
        'Pruebas repetidas hasta dar con el peso': 'Vários testes até acertar o peso',
        'Búsqueda por mitades automática': 'Busca binária automática',
        'Depende del programa o web usada': 'Depende do programa ou site usado',
        'El archivo no sale del navegador': 'O arquivo não sai do navegador',
        'Varias imágenes': 'Várias imagens',
        'Una por una': 'Uma por uma',
        'Lote y descarga en ZIP': 'Lote e download em ZIP',
        'Preguntas frecuentes': 'Perguntas frequentes',
        'Lo que falla en otros compresores': 'O que falha em outros compressores',
        '¿Por qué no bajar la calidad al 50 % y ya?': 'Por que não simplesmente usar 50% de qualidade?',
        'Porque dos fotos del mismo peso pueden comprimirse de forma muy distinta: una con mucho detalle pesa bastante más que otra de color plano a la misma calidad. Hay que probar cada archivo, y eso es lo que hace KBFit automáticamente.': 'Porque duas fotos do mesmo peso podem comprimir-se de forma muito distinta: uma com muito detalhe pesa bem mais que outra de cor plana na mesma qualidade. É preciso testar cada arquivo, e é isso que a KBFit faz automaticamente.',
        '¿Se suben mis fotos a algún servidor?': 'Minhas fotos são enviadas a algum servidor?',
        'No. Todo ocurre en tu navegador con la API Canvas. Carga la página, desconecta internet y sigue funcionando.': 'Não. Tudo acontece no seu navegador com a API Canvas. Carregue a página, desconecte a internet e continua funcionando.',
        '¿Se pierden las dimensiones?': 'As dimensões mudam?',
        'No por defecto: se conservan los píxeles y solo cambia la compresión. Si aun así no cabe, se reduce la resolución poco a poco. Puedes fijar un máximo en opciones avanzadas.': 'Não por padrão: os pixels são preservados e só a compressão muda. Se ainda não couber, a resolução é reduzida aos poucos. Você pode definir um máximo nas opções avançadas.',
        '¿JPG o WebP?': 'JPG ou WebP?',
        'JPG lo acepta casi cualquier portal. WebP conserva la transparencia y pesa menos, pero algunos formularios antiguos no lo admiten. La codificación WebP tarda un poco más.': 'Quase todo portal aceita JPG. O WebP mantém a transparência e pesa menos, mas alguns formulários antigos não o aceitam. A codificação WebP demora um pouco mais.',
        '¿Y si el portal pide un rango de KB?': 'E se o portal pedir um intervalo de KB?',
        'Escribe también el mínimo. Si el resultado queda corto, se rellena de forma segura hasta alcanzarlo (solo en JPG).': 'Informe também o mínimo. Se o resultado ficar aquém, ele é preenchido com segurança (apenas em JPG).',
        'Atajos': 'Atalhos',
        'Abren la herramienta con el tamaño ya puesto:': 'Abrem a ferramenta com o tamanho já definido:',
        'Comprimir a 20 KB': 'Comprimir para 20 KB',
        'Comprimir a 50 KB': 'Comprimir para 50 KB',
        'Comprimir a 100 KB': 'Comprimir para 100 KB',
        'Comprimir a 200 KB': 'Comprimir para 200 KB',
        'Foto 400 × 514 ': 'Foto 400 × 514 ',
        'Foto cuadrada 600 × 600 ': 'Foto quadrada 600 × 600 ',
        'Una herramienta pequeña para un problema molesto.': 'Uma ferramenta pequena para um problema irritante.',
        'Sin cuentas · Sin rastreadores · Sin subidas': 'Sem contas · Sem rastreadores · Sem envios',
        'Saltar al contenido principal': 'Ir para o conteúdo principal',
        '>Herramienta</a>': '>Ferramenta</a>',
        '>Método</a>': '>Método</a>',
        '>Preguntas</a>': '>Perguntas</a>',
        'Sin subidas <span class="stamp-dot"': 'Sem envios <span class="stamp-dot"',
        'Herramienta web que reduce imágenes a un tamaño máximo exacto en kilobytes, ajustando calidad y resolución automáticamente, sin enviar los archivos a ningún servidor.': 'Ferramenta web que reduz imagens a um tamanho máximo exato em quilobytes, ajustando qualidade e resolução automaticamente, sem enviar os arquivos a nenhum servidor.',
        'Compresor de imágenes a tamaño exacto en KB': 'Compressor de imagens para tamanho exato em KB',
        'Compresión de imágenes': 'Compressão de imagens',
        'Cualquiera (navegador web)': 'Qualquer (navegador web)',
        'Requiere JavaScript y HTML5 Canvas': 'Requer JavaScript e HTML5 Canvas',
        'Compresión a una medida exacta en KB': 'Compressão para um tamanho exato em KB',
        'Procesamiento local en el navegador sin subidas': 'Processamento local no navegador, sem envios',
        'Lote de imágenes y descarga en ZIP': 'Lote de imagens e download em ZIP',
        'Límites de ancho y alto en píxeles con recorte opcional': 'Limites de largura e altura em pixels com recorte opcional',
        'Salida JPG o WebP': 'Saída JPG ou WebP',
        'Cómo comprimir una imagen a un tamaño exacto en KB': 'Como comprimir uma imagem para um tamanho exato em KB',
        'Método para reducir una foto al límite de peso que exige un formulario sin perder el encuadre ni subir el archivo a un servidor.': 'Método para reduzir uma foto ao limite de peso exigido por um formulário sem perder o enquadramento nem enviar o arquivo a um servidor.',
        'Un navegador web': 'Um navegador web',
        'Una imagen JPG, PNG o WebP': 'Uma imagem JPG, PNG ou WebP',
        'Escribe los KB que exige el formulario, o elige uno de los presets de 20, 50, 100, 200 o 500 KB.': 'Informe os KB exigidos pelo formulário, ou escolha um dos presets de 20, 50, 100, 200 ou 500 KB.',
        'La herramienta busca el mayor nivel de calidad que cabe en ese peso. Si no cabe, reduce la resolución poco a poco.': 'A ferramenta busca a maior qualidade que cabe nesse peso. Se não couber, reduz a resolução aos poucos.',
        'Obtienes el archivo más grande posible por debajo del límite, sin marcas de agua y sin subir la imagen a ningún servidor.': 'Você obtém o maior arquivo possível abaixo do limite, sem marcas d’água e sem enviar a imagem a nenhum servidor.',
    },
}

FLAGS = {
    'es': '<rect width="24" height="16" fill="#AA151B"/><rect y="4" width="24" height="8" fill="#F1BF00"/>',
    'en': '<rect width="24" height="16" fill="#012169"/><path d="M0 0 24 16M24 0 0 16" stroke="#fff" stroke-width="4"/><path d="M0 0 24 16M24 0 0 16" stroke="#C8102E" stroke-width="2"/><path d="M12 0v16M0 8h24" stroke="#fff" stroke-width="6"/><path d="M12 0v16M0 8h24" stroke="#C8102E" stroke-width="3.5"/>',
    'fr': '<rect width="8" height="16" fill="#002395"/><rect x="8" width="8" height="16" fill="#fff"/><rect x="16" width="8" height="16" fill="#ED2939"/>',
    'pt': '<rect width="24" height="16" fill="#009C3B"/><path d="M12 1.5 22 8 12 14.5 2 8Z" fill="#FFDF00"/><circle cx="12" cy="8" r="3.1" fill="#002776"/>',
}
LABELS = {'es': 'Español', 'en': 'English', 'fr': 'Français', 'pt': 'Português'}
CODES = {'es': 'ES', 'en': 'EN', 'fr': 'FR', 'pt': 'PT'}


def lang_switch(current):
    entries = []
    for code in ('es', 'en', 'fr', 'pt'):
        if code == current:
            href = 'index.html'
        elif current == 'es':
            href = code + '/index.html'
        elif code == 'es':
            href = '../index.html'
        else:
            href = '../' + code + '/index.html'
        current_attrs = ' class="lang is-current" aria-current="page"' if code == current else ' class="lang"'
        entries.append(
            '        <a' + current_attrs + ' href="' + href + '" hreflang="' + code +
            '" lang="' + code + '" title="' + LABELS[code] + '">\n'
            '          <svg viewBox="0 0 24 16" aria-hidden="true">' + FLAGS[code] + '</svg><span>' +
            CODES[code] + '</span>\n        </a>'
        )
    return '<nav class="lang-switch" aria-label="Idioma">\n' + '\n'.join(entries) + '\n      </nav>'


def build(lang):
    with io.open(SOURCE, encoding='utf-8') as fh:
        html = fh.read()

    missing = []
    for old, new in HEAD[lang].items():
        if old not in html:
            missing.append('HEAD: ' + old[:60])
        html = html.replace(old, new)

    # Las claves más largas primero para evitar reemplazos parciales.
    for old in sorted(TEXT[lang], key=len, reverse=True):
        if old not in html:
            missing.append('TEXT: ' + old[:60])
        html = html.replace(old, TEXT[lang][old])

    html = html.replace('href="styles.css"', 'href="../styles.css"')
    html = html.replace('src="zip.js"', 'src="../zip.js"')
    html = html.replace('src="app.js"', 'src="../app.js"')

    html = re.sub(r'<nav class="lang-switch".*?</nav>', lang_switch(lang), html, count=1, flags=re.S)

    out_dir = os.path.join(ROOT, lang)
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    out_path = os.path.join(out_dir, 'index.html')
    with io.open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print(('{}: {} bytes'.format(out_path, len(html.encode('utf-8')))))
    if missing:
        print('  AVISO: {} cadenas no encontradas:'.format(len(missing)))
        for item in missing[:15]:
            print('   - ' + item)


if __name__ == '__main__':
    for code in ('en', 'fr', 'pt'):
        build(code)
