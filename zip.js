/* zip.js — escritor mínimo de archivos ZIP (método "store", sin dependencias).
   Se usa solo para empaquetar las imágenes resultantes en una sola descarga. */
(function (global) {
  'use strict';

  var CRC_TABLE = (function () {
    var table = new Uint32Array(256);
    for (var n = 0; n < 256; n++) {
      var c = n;
      for (var k = 0; k < 8; k++) {
        c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      }
      table[n] = c >>> 0;
    }
    return table;
  }());

  function crc32(bytes) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++) {
      c = CRC_TABLE[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    }
    return (c ^ 0xFFFFFFFF) >>> 0;
  }

  function u16(value) {
    var b = new Uint8Array(2);
    new DataView(b.buffer).setUint16(0, value, true);
    return b;
  }

  function u32(value) {
    var b = new Uint8Array(4);
    new DataView(b.buffer).setUint32(0, value >>> 0, true);
    return b;
  }

  function concat(chunks) {
    var total = 0, i;
    for (i = 0; i < chunks.length; i++) total += chunks[i].length;
    var out = new Uint8Array(total), offset = 0;
    for (i = 0; i < chunks.length; i++) {
      out.set(chunks[i], offset);
      offset += chunks[i].length;
    }
    return out;
  }

  function dosStamp(date) {
    return {
      time: (date.getHours() << 11) | (date.getMinutes() << 5) | (date.getSeconds() >> 1),
      date: ((date.getFullYear() - 1980) << 9) | ((date.getMonth() + 1) << 5) | date.getDate()
    };
  }

  /**
   * Crea un Blob ZIP a partir de [{ name: string, bytes: Uint8Array }].
   */
  function makeZip(files) {
    var now = dosStamp(new Date());
    var encoder = new TextEncoder();
    var locals = [], central = [], offset = 0;

    files.forEach(function (file) {
      var name = encoder.encode(file.name.replace(/[\/\\]/g, '_'));
      var data = file.bytes;
      var crc = crc32(data);

      locals.push(concat([
        u32(0x04034b50), u16(20), u16(0), u16(0),
        u16(now.time), u16(now.date),
        u32(crc), u32(data.length), u32(data.length),
        u16(name.length), u16(0), name, data
      ]));

      central.push(concat([
        u32(0x02014b50), u16(20), u16(20), u16(0), u16(0),
        u16(now.time), u16(now.date),
        u32(crc), u32(data.length), u32(data.length),
        u16(name.length), u16(0), u16(0), u16(0), u16(0),
        u32(0), u32(offset), name
      ]));

      offset += 30 + name.length + data.length;
    });

    var centralBytes = concat(central);
    var end = concat([
      u32(0x06054b50), u16(0), u16(0),
      u16(files.length), u16(files.length),
      u32(centralBytes.length), u32(offset), u16(0)
    ]);

    // Ojo: new Blob(uint8array) trata el array como una secuencia de números y
    // genera texto; hay que envolverlo en un array para que sea datos binarios.
    return new Blob([concat(locals.concat([centralBytes, end]))], { type: 'application/zip' });
  }

  global.makeZip = makeZip;
}(window));
