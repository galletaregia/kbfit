/* KBFit — lógica de la aplicación.
   Todo se ejecuta en el navegador: no hay peticiones de red ni APIs de pago. */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var els = {
    dropzone: $('dropzone'), fileInput: $('fileInput'), fileList: $('fileList'), fileCount: $('fileCount'),
    targetKb: $('targetKb'), minKb: $('minKb'), maxW: $('maxW'), maxH: $('maxH'),
    format: $('format'), stripMeta: $('stripMeta'), cropToFit: $('cropToFit'),
    presets: $('presets'), targetHint: $('targetHint'),
    compressBtn: $('compressBtn'), progressWrap: $('progressWrap'), progressBar: $('progressBar'),
    progressTrack: $('progressTrack'), progressText: $('progressText'),
    emptyState: $('emptyState'), resultsList: $('resultsList'),
    resultsPanel: document.querySelector('.panel-results'), downloadAll: $('downloadAll')
  };

  var state = { files: [], results: [], busy: false };
  var seq = 0;

  /* Textos generados por JS. El resto del contenido vive en el HTML de cada idioma. */
  var I18N = {
    es: {
      locale: 'es-ES', fileOne: 'archivo', fileMany: 'archivos',
      removeFile: 'Quitar archivo', removeFileLabel: 'Quitar ', removeResult: 'Quitar resultado ',
      compress: 'Comprimir imágenes', compressing: 'Comprimiendo…',
      processing: 'Procesando {a} de {b}…', done: 'Listo · {a} de {b} imágenes',
      hint: 'Objetivo: {a} KB ({b} bytes) por imagen.',
      tooSmall: 'El archivo es demasiado pequeño para comprimirlo.',
      encodeError: 'El navegador no pudo codificar la imagen.',
      zipError: 'No se pudo crear el ZIP: ', download: 'Descargar',
      quality: 'calidad', impossible: 'límite muy bajo: se redujo al mínimo posible'
    },
    en: {
      locale: 'en-US', fileOne: 'file', fileMany: 'files',
      removeFile: 'Remove file', removeFileLabel: 'Remove ', removeResult: 'Remove result ',
      compress: 'Compress images', compressing: 'Compressing…',
      processing: 'Processing {a} of {b}…', done: 'Done · {a} of {b} images',
      hint: 'Target: {a} KB ({b} bytes) per image.',
      tooSmall: 'The file is too small to compress.',
      encodeError: 'The browser could not encode the image.',
      zipError: 'Could not create the ZIP: ', download: 'Download',
      quality: 'quality', impossible: 'limit too low: reduced as far as possible'
    },
    fr: {
      locale: 'fr-FR', fileOne: 'fichier', fileMany: 'fichiers',
      removeFile: 'Retirer le fichier', removeFileLabel: 'Retirer ', removeResult: 'Retirer le résultat ',
      compress: 'Compresser les images', compressing: 'Compression…',
      processing: 'Traitement de {a} sur {b}…', done: 'Terminé · {a}/{b} images',
      hint: 'Objectif : {a} Ko ({b} octets) par image.',
      tooSmall: 'Le fichier est trop petit pour être compressé.',
      encodeError: 'Le navigateur n’a pas pu encoder l’image.',
      zipError: 'Impossible de créer le ZIP : ', download: 'Télécharger',
      quality: 'qualité', impossible: 'limite trop basse : réduite au minimum possible'
    },
    pt: {
      locale: 'pt-BR', fileOne: 'arquivo', fileMany: 'arquivos',
      removeFile: 'Remover arquivo', removeFileLabel: 'Remover ', removeResult: 'Remover resultado ',
      compress: 'Comprimir imagens', compressing: 'Comprimindo…',
      processing: 'Processando {a} de {b}…', done: 'Pronto · {a} de {b} imagens',
      hint: 'Alvo: {a} KB ({b} bytes) por imagem.',
      tooSmall: 'O arquivo é pequeno demais para comprimir.',
      encodeError: 'O navegador não conseguiu codificar a imagem.',
      zipError: 'Não foi possível criar o ZIP: ', download: 'Baixar',
      quality: 'qualidade', impossible: 'limite muito baixo: reduzido ao mínimo possível'
    }
  };
  var lang = I18N[document.documentElement.lang] ? document.documentElement.lang : 'es';
  var tr = I18N[lang];
  function tpl(text, values) {
    return text.replace(/\{(\w+)\}/g, function (_, key) { return values[key]; });
  }

  /* ---------- utilidades ---------- */

  function uid() { return 'f' + (++seq); }

  function fmtBytes(n) {
    if (!isFinite(n)) return '—';
    var kb = lang === 'fr' ? ' Ko' : ' KB';
    var mb = lang === 'fr' ? ' Mo' : ' MB';
    if (n < 1024) return n + ' B';
    if (n < 1024 * 1024) return (n / 1024).toFixed(n < 10240 ? 1 : 0) + kb;
    return (n / 1048576).toFixed(2) + mb;
  }

  function outputName(name, format) {
    var ext = format === 'image/webp' ? 'webp' : 'jpg';
    return name.replace(/\.[^.]+$/, '') + '-kbfit.' + ext;
  }

  function uniqueName(name, existing) {
    var used = existing.map(function (f) { return f.name; });
    if (used.indexOf(name) === -1) return name;
    var dot = name.lastIndexOf('.'), base = dot > 0 ? name.slice(0, dot) : name, ext = dot > 0 ? name.slice(dot) : '';
    var i = 2;
    while (used.indexOf(base + '-' + i + ext) !== -1) i++;
    return base + '-' + i + ext;
  }

  function settings() {
    var kb = parseInt(els.targetKb.value, 10);
    var min = parseInt(els.minKb.value, 10);
    var safeKb = isFinite(kb) && kb > 0 ? kb : 50;
    return {
      targetKb: safeKb,
      targetBytes: safeKb * 1024,
      minBytes: isFinite(min) && min > 0 ? min * 1024 : 0,
      maxW: parseInt(els.maxW.value, 10) || 0,
      maxH: parseInt(els.maxH.value, 10) || 0,
      format: els.format.value,
      stripMeta: els.stripMeta.checked,
      crop: els.cropToFit.checked
    };
  }

  function updateHint() {
    var s = settings();
    els.targetHint.textContent = tpl(tr.hint, {
      a: s.targetKb,
      b: (s.targetKb * 1024).toLocaleString(tr.locale)
    });
    Array.prototype.forEach.call(els.presets.querySelectorAll('button'), function (b) {
      b.classList.toggle('active', parseInt(b.dataset.kb, 10) === s.targetKb);
    });
  }

  function updateCompressButton() {
    els.compressBtn.disabled = state.busy || state.files.length === 0;
  }

  /* ---------- carga de archivos ---------- */

  function addFiles(fileList) {
    var added = 0;
    Array.prototype.forEach.call(fileList, function (file) {
      if (!file.type || file.type.indexOf('image/') !== 0) return;
      if (file.size > 20 * 1024 * 1024) return;
      state.files.push({ id: uid(), file: file, preview: URL.createObjectURL(file) });
      added++;
    });
    if (added) renderFiles();
  }

  function renderFiles() {
    els.fileCount.textContent = state.files.length + ' ' + (state.files.length === 1 ? tr.fileOne : tr.fileMany);
    els.fileList.textContent = '';

    state.files.forEach(function (entry, index) {
      var li = document.createElement('li');
      li.className = 'file-item';

      var img = document.createElement('img');
      img.className = 'file-thumb'; img.src = entry.preview; img.alt = '';
      img.width = 34; img.height = 34;

      var meta = document.createElement('div');
      meta.className = 'file-meta';
      var name = document.createElement('span');
      name.className = 'file-name'; name.textContent = entry.file.name; name.title = entry.file.name;
      var size = document.createElement('span');
      size.className = 'file-size'; size.textContent = fmtBytes(entry.file.size);
      meta.appendChild(name); meta.appendChild(size);

      var remove = document.createElement('button');
      remove.type = 'button'; remove.className = 'icon-btn'; remove.textContent = '×';
      remove.title = tr.removeFile; remove.setAttribute('aria-label', tr.removeFileLabel + entry.file.name);
      remove.addEventListener('click', function () {
        URL.revokeObjectURL(entry.preview);
        state.files.splice(index, 1);
        renderFiles();
      });

      li.appendChild(img); li.appendChild(meta); li.appendChild(remove);
      els.fileList.appendChild(li);
    });

    updateCompressButton();
  }

  /* ---------- imagen y codificación ---------- */

  function loadImage(file) {
    if (typeof createImageBitmap === 'function') {
      return createImageBitmap(file, { imageOrientation: 'from-image' })
        .then(function (bmp) {
          return { source: bmp, width: bmp.width, height: bmp.height, close: function () { bmp.close(); } };
        })
        .catch(function () { return loadViaImageElement(file); });
    }
    return loadViaImageElement(file);
  }

  function loadViaImageElement(file) {
    var url = URL.createObjectURL(file);
    var img = new Image();
    img.src = url;
    return img.decode().then(function () {
      return {
        source: img, width: img.naturalWidth, height: img.naturalHeight,
        close: function () { URL.revokeObjectURL(url); }
      };
    });
  }

  function fitDims(w, h, scale, maxW, maxH, crop) {
    if (crop && maxW && maxH) {
      return { w: Math.max(1, Math.round(maxW * scale)), h: Math.max(1, Math.round(maxH * scale)), cover: true };
    }
    var nw = w * scale, nh = h * scale;
    if (maxW || maxH) {
      var factor = Math.min(maxW ? maxW / nw : Infinity, maxH ? maxH / nh : Infinity, 1);
      if (factor < 1) { nw *= factor; nh *= factor; }
    }
    return { w: Math.max(1, Math.round(nw)), h: Math.max(1, Math.round(nh)), cover: false };
  }

  function makeCanvas(source, w, h, opaque, cover) {
    var canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    var ctx = canvas.getContext('2d', { alpha: !opaque });
    if (opaque) { ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h); }
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';

    if (cover) {
      // Escala para cubrir todo el lienzo y recorta el exceso por el centro.
      var ratio = Math.max(w / source.width, h / source.height);
      var dw = source.width * ratio, dh = source.height * ratio;
      ctx.drawImage(source.source, (w - dw) / 2, (h - dh) / 2, dw, dh);
    } else {
      ctx.drawImage(source.source, 0, 0, w, h);
    }
    return canvas;
  }

  function encode(canvas, type, quality) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (blob) {
        if (blob) resolve(blob); else reject(new Error(tr.encodeError));
      }, type, quality);
    });
  }

  /* Extrae segmentos APPn (EXIF, ICC, XMP…) de un JPG original. */
  function extractAppSegments(file) {
    return file.arrayBuffer().then(function (buf) {
      var bytes = new Uint8Array(buf);
      if (bytes[0] !== 0xFF || bytes[1] !== 0xD8) return null;
      var segments = [], i = 2;
      while (i + 4 <= bytes.length) {
        if (bytes[i] !== 0xFF) break;
        var marker = bytes[i + 1];
        if (marker === 0xD9 || marker === 0xDA) break;
        var len = (bytes[i + 2] << 8) | bytes[i + 3];
        if (len < 2 || i + 2 + len > bytes.length) break;
        if (marker >= 0xE0 && marker <= 0xEF) segments.push(bytes.slice(i, i + 2 + len));
        i += 2 + len;
      }
      return segments.length ? segments : null;
    });
  }

  function injectSegments(blob, segments) {
    return blob.arrayBuffer().then(function (buf) {
      var bytes = new Uint8Array(buf);
      if (bytes[0] !== 0xFF || bytes[1] !== 0xD8) return blob;
      return new Blob([bytes.slice(0, 2)].concat(segments, [bytes.slice(2)]), { type: 'image/jpeg' });
    });
  }

  /* Rellena con bytes inertes tras el marcador EOI para alcanzar un mínimo.
     Los decodificadores JPG ignoran todo lo que viene después de FFD9. */
  function padJpeg(blob, minBytes) {
    if (blob.size >= minBytes) return Promise.resolve(blob);
    return blob.arrayBuffer().then(function (buf) {
      var out = new Uint8Array(minBytes);
      out.set(new Uint8Array(buf));
      return new Blob([out], { type: 'image/jpeg' });
    });
  }

  /**
   * Comprime una imagen hasta dejarla lo más cerca posible del objetivo.
   * Estrategia: búsqueda binaria de calidad; si ni con la calidad mínima cabe,
   * se reduce la resolución un 20 % y se repite.
   */
  async function compressOne(entry, s) {
    const source = await loadImage(entry.file);
    try {
      let metaSegments = null;
      let metaOverhead = 0;

      if (s.format === 'image/jpeg' && !s.stripMeta) {
        const segs = await extractAppSegments(entry.file);
        if (segs) {
          metaSegments = segs;
          metaOverhead = segs.reduce(function (sum, seg) { return sum + seg.length; }, 0) + 4;
        }
      }

      const target = Math.max(512, s.targetBytes - metaOverhead);
      let scale = 1, best = null, last = null, lastDims = null;

      for (let outer = 0; outer < 18; outer++) {
        const dims = fitDims(source.width, source.height, scale, s.maxW, s.maxH, s.crop);
        if (dims.w < 16 || dims.h < 16) break;
        lastDims = dims;
        const canvas = makeCanvas(source, dims.w, dims.h, s.format === 'image/jpeg', dims.cover);
        let lo = 0.02, hi = 1, localBest = null;
        // WebP tarda ~14x más que JPG por codificación; usamos menos pasos.
        const steps = s.format === 'image/webp' ? 6 : 10;

        for (let i = 0; i < steps; i++) {
          const q = (lo + hi) / 2;
          const blob = await encode(canvas, s.format, q);
          last = { blob: blob, q: q };
          if (blob.size <= target) {
            localBest = { blob: blob, quality: q, width: dims.w, height: dims.h };
            lo = q;
          } else {
            hi = q;
          }
        }

        if (localBest) { best = localBest; break; }
        scale *= 0.8;
      }

      if (!best) {
        if (!last || !lastDims) throw new Error(tr.tooSmall);
        best = { blob: last.blob, quality: last.q, width: lastDims.w, height: lastDims.h, impossible: true };
      }

      let blob = best.blob;
      if (metaSegments) blob = await injectSegments(blob, metaSegments);
      if (s.minBytes) blob = await padJpeg(blob, s.minBytes);

      return {
        blob: blob, width: best.width, height: best.height,
        quality: best.quality, impossible: !!best.impossible
      };
    } finally {
      source.close();
    }
  }

  /* ---------- resultados y descargas ---------- */

  function renderResults() {
    var done = state.results.filter(function (r) { return r.status === 'done'; });
    els.emptyState.hidden = state.results.length > 0;
    els.downloadAll.disabled = done.length === 0;
    els.resultsList.textContent = '';

    state.results.forEach(function (r, index) {
      var card = document.createElement('article');
      card.className = 'result-card' + (r.status === 'error' ? ' error' : '');
      card.setAttribute('role', 'listitem');

      var thumb = document.createElement('img');
      thumb.className = 'result-thumb'; thumb.src = r.thumb; thumb.alt = '';
      thumb.width = window.innerWidth < 640 ? 46 : 52;
      thumb.height = thumb.width;

      var info = document.createElement('div');
      info.className = 'result-info';
      var name = document.createElement('div');
      name.className = 'result-name'; name.textContent = r.name; name.title = r.name;
      info.appendChild(name);

      if (r.status === 'done') {
        var nums = document.createElement('div');
        nums.className = 'result-nums';
        var old = document.createElement('span'); old.className = 'old'; old.textContent = fmtBytes(r.original);
        var arrow = document.createElement('span'); arrow.className = 'arrow'; arrow.textContent = '→';
        var neu = document.createElement('span'); neu.className = 'new'; neu.textContent = fmtBytes(r.blob.size);
        nums.appendChild(old); nums.appendChild(arrow); nums.appendChild(neu);
        if (r.original > 0) {
          var pct = Math.max(0, Math.round((1 - r.blob.size / r.original) * 100));
          if (pct > 0) {
            var save = document.createElement('span'); save.className = 'savings'; save.textContent = '-' + pct + '%';
            nums.appendChild(save);
          }
        }
        info.appendChild(nums);
        var detail = document.createElement('div');
        detail.className = 'result-detail';
        detail.textContent = r.width + '×' + r.height + ' px · ' + tr.quality + ' ' + Math.round(r.quality * 100) + '%' +
          (r.impossible ? ' · ' + tr.impossible : '');
        info.appendChild(detail);
      } else {
        var err = document.createElement('div');
        err.className = 'result-error-text'; err.textContent = r.error;
        info.appendChild(err);
      }

      var actions = document.createElement('div');
      actions.className = 'result-actions';
      if (r.status === 'done') {
        var btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'dl-btn'; btn.textContent = tr.download;
        btn.addEventListener('click', function () { triggerDownload(r.blob, r.name); });
        actions.appendChild(btn);
      }
      var del = document.createElement('button');
      del.type = 'button'; del.className = 'icon-btn'; del.textContent = '×';
      del.title = tr.removeResult.trim(); del.setAttribute('aria-label', tr.removeResult + r.name);
      del.addEventListener('click', function () {
        state.results.splice(index, 1);
        renderResults();
      });
      actions.appendChild(del);

      card.appendChild(thumb); card.appendChild(info); card.appendChild(actions);
      els.resultsList.appendChild(card);
    });
  }

  function triggerDownload(blob, name) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 30000);
  }

  function downloadAll() {
    var done = state.results.filter(function (r) { return r.status === 'done'; });
    if (!done.length) return;
    var files = [];
    var chain = Promise.resolve();
    done.forEach(function (r) {
      chain = chain.then(function () {
        return r.blob.arrayBuffer().then(function (buf) {
          var name = uniqueName(r.name, files);
          files.push({ name: name, bytes: new Uint8Array(buf) });
        });
      });
    });
    chain.then(function () {
      triggerDownload(makeZip(files), 'kbfit-imagenes.zip');
    }).catch(function (err) {
      window.alert(tr.zipError + err.message);
    });
  }

  function compressAll() {
    if (state.busy || !state.files.length) return;
    state.busy = true;
    els.resultsPanel.setAttribute('aria-busy', 'true');
    updateCompressButton();
    els.compressBtn.classList.add('busy');
    els.compressBtn.querySelector('.btn-label').textContent = tr.compressing;
    els.downloadAll.disabled = true;
    els.progressWrap.hidden = false;
    state.results = [];
    renderResults();

    var s = settings();
    var total = state.files.length;
    var chain = Promise.resolve();

    state.files.forEach(function (entry, index) {
      chain = chain.then(function () {
        var percent = Math.round(index / total * 100);
        els.progressText.textContent = tpl(tr.processing, { a: index + 1, b: total });
        els.progressBar.style.width = percent + '%';
        els.progressTrack.setAttribute('aria-valuenow', String(percent));
        return compressOne(entry, s).then(function (out) {
          state.results.push({
            name: outputName(entry.file.name, s.format), original: entry.file.size,
            blob: out.blob, thumb: entry.preview, width: out.width, height: out.height,
            quality: out.quality, impossible: out.impossible, status: 'done'
          });
        }).catch(function (err) {
          state.results.push({
            name: entry.file.name, original: entry.file.size, thumb: entry.preview,
            status: 'error', error: err.message || String(err)
          });
        }).then(function () { renderResults(); });
      });
    });

    chain.then(function () {
      var ok = state.results.filter(function (r) { return r.status === 'done'; }).length;
      els.progressBar.style.width = '100%';
      els.progressTrack.setAttribute('aria-valuenow', '100');
      els.progressText.textContent = tpl(tr.done, { a: ok, b: total });
      els.resultsPanel.setAttribute('aria-busy', 'false');
      state.busy = false;
      els.compressBtn.classList.remove('busy');
      els.compressBtn.querySelector('.btn-label').textContent = tr.compress;
      updateCompressButton();
      renderResults();
      setTimeout(function () { els.progressWrap.hidden = true; }, 1600);
    });
  }

  /* ---------- eventos ---------- */

  els.dropzone.addEventListener('click', function () { els.fileInput.click(); });
  els.dropzone.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); els.fileInput.click(); }
  });
  els.fileInput.addEventListener('change', function (e) {
    addFiles(e.target.files);
    e.target.value = '';
  });
  ['dragenter', 'dragover'].forEach(function (type) {
    els.dropzone.addEventListener(type, function (e) { e.preventDefault(); els.dropzone.classList.add('dragover'); });
  });
  ['dragleave', 'drop'].forEach(function (type) {
    els.dropzone.addEventListener(type, function (e) { e.preventDefault(); els.dropzone.classList.remove('dragover'); });
  });
  els.dropzone.addEventListener('drop', function (e) {
    if (e.dataTransfer && e.dataTransfer.files) addFiles(e.dataTransfer.files);
  });

  els.presets.addEventListener('click', function (e) {
    var btn = e.target.closest('button[data-kb]');
    if (!btn) return;
    els.targetKb.value = btn.dataset.kb;
    updateHint();
  });
  [els.targetKb, els.minKb].forEach(function (input) { input.addEventListener('input', updateHint); });

  els.compressBtn.addEventListener('click', compressAll);
  els.downloadAll.addEventListener('click', downloadAll);

  /* Parámetros de URL: ?kb=50&w=400&h=514&format=image/webp */
  (function applyQuery() {
    var q = new URLSearchParams(window.location.search);
    if (q.has('kb')) els.targetKb.value = q.get('kb');
    if (q.has('min')) els.minKb.value = q.get('min');
    if (q.has('w')) els.maxW.value = q.get('w');
    if (q.has('h')) els.maxH.value = q.get('h');
    if (q.has('format') && (q.get('format') === 'image/webp' || q.get('format') === 'image/jpeg')) {
      els.format.value = q.get('format');
    }
    if (q.get('crop') === '1') els.cropToFit.checked = true;
    updateHint();
  }());

  /* Pequeña API de prueba para verificar el motor desde la consola del navegador. */
  window.KBFitTest = {
    compressOne: compressOne,
    settings: settings,
    makeZip: function (files) { return makeZip(files); },
    version: '1.0.0'
  };
}());
