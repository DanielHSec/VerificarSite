"use strict";
const bcb =
  "https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf";
const verifyPay = bi(
  "Compare o beneficiário e o valor no banco antes de confirmar. Dígitos válidos não comprovam a identidade do recebedor.",
  "Check the recipient and amount in your banking app. Valid check digits cannot prove the recipient's identity.",
);
const absent = bi("Não informado", "Not given");
const money = (value) =>
  bi("R$ " + value.toFixed(2).replace(".", ","), "BRL " + value.toFixed(2));
function requireField(condition) {
  if (!condition) throw Error();
}
function parseTLV(text) {
  const tags = new Map();
  for (let i = 0; i < text.length;) {
    const header = text.slice(i, i + 4);
    const id = header.slice(0, 2),
      size = Number(header.slice(2));
    i += 4;
    requireField(
      /^\d{4}$/.test(header) &&
        size &&
        i + size <= text.length &&
        !tags.has(id),
    );
    tags.set(id, text.slice(i, i + size));
    i += size;
  }
  return Object.fromEntries(tags);
}
function crc16(text) {
  let crc = 65535;
  for (const b of new TextEncoder().encode(text)) {
    crc ^= b << 8;
    for (let bit = 0; bit < 8; bit++)
      crc = ((crc << 1) ^ (crc & 32768 ? 0x1021 : 0)) & 65535;
  }
  return crc.toString(16).padStart(4, "0").toUpperCase();
}
function pix(text) {
  requireField(text.length <= 1024);
  text = text.replace(/^[ \r\n\t]+|[ \r\n\t]+$/g, "");
  requireField(
    text.length <= 1024 &&
      /^[ -~À-ÖØ-öø-ÿ]+$/.test(text) &&
      text.startsWith("000201") &&
      /6304[\da-f]{4}$/i.test(text),
  );
  const tags = parseTLV(text);
  requireField(
    Object.entries(tags).every(
      ([k, v]) => ["59", "60"].includes(k) || /^[ -~]+$/.test(v),
    ),
  );
  const ids = Object.keys(tags)
    .filter((x) => +x >= 26 && +x <= 51)
    .map((x) => parseTLV(tags[x]))
    .filter((t) => t["00"]?.toLowerCase() === "br.gov.bcb.pix");
  requireField(
    ids.length === 1 &&
      /^\d{4}$/.test(tags[52]) &&
      tags[53] === "986" &&
      tags[58] === "BR" &&
      tags[59]?.trim() &&
      tags[59].length <= 25 &&
      tags[60]?.trim() &&
      tags[60].length <= 15,
  );
  const key = ids[0]["01"],
    path = ids[0][25],
    amount = tags[54],
    tx = parseTLV(tags[62] || "")["05"];
  requireField(
    Boolean(key) !== Boolean(path) &&
      /^(?:\*{3}|[a-zA-Z0-9]{1,25})$/.test(tx || ""),
  );
  if (path)
    requireField(
      /^[a-z0-9.-]+\/\S+$/i.test(path) &&
        path.length <= 77 &&
        tags["01"] !== "11",
    );
  if (key)
    requireField(key.length <= 77 && !/\s/.test(key) && tags["01"] !== "12");
  requireField(!tags["01"] || ["11", "12"].includes(tags["01"]));
  requireField(
    !amount || (/^\d{1,10}(\.\d{1,2})?$/.test(amount) && Number(amount) > 0),
  );
  const ok = tags[63].toUpperCase() === crc16(text.slice(0, -4));
  const items = [
    finding(
      "pix.crc",
      bi("Integridade CRC", "CRC integrity"),
      ok
        ? bi("CRC confere", "CRC matches")
        : bi("CRC divergente", "CRC mismatch"),
      bi(
        "O CRC detecta erros de cópia. Pode ser recalculado por qualquer pessoa.",
        "A CRC detects copy errors. Anyone can recalculate it.",
      ),
      ok ? 0 : 35,
      bcb,
      verifyPay,
      ok ? "ok" : "sinal",
    ),
  ];
  if (path)
    items.push(
      finding(
        "pix.dynamic",
        bi("Dados da cobrança", "Payment details"),
        bi("Cobrança dinâmica não consultada", "Dynamic request not retrieved"),
        bi(
          "O endereço no código não foi aberto. O valor final pode ser diferente.",
          "The encoded address was not opened. The final amount can differ.",
        ),
        0,
        bcb,
        verifyPay,
        "falhou",
      ),
    );
  if (/[^ -~]/.test(text))
    items.push(
      finding(
        "pix.charset",
        bi("Caracteres acentuados", "Accented characters"),
        bi("Leitura tolerante", "Tolerant parsing"),
        bi(
          "O CRC usa o texto original em UTF-8. A compatibilidade com o banco não foi verificada.",
          "The CRC uses the original UTF-8 text. Bank compatibility is unverified.",
        ),
        0,
        bcb,
        verifyPay,
        "falhou",
      ),
    );
  const report = localReport(
    "pix",
    items,
    ok
      ? verifyPay
      : bi(
          "Não pague. Peça outro código pelo canal oficial.",
          "Do not pay. Request another code through the official channel.",
        ),
  );
  report.fields = [
    [
      bi("Modalidade", "Type"),
      path ? bi("Dinâmico", "Dynamic") : bi("Estático", "Static"),
    ],
    [bi("Nome declarado", "Declared name"), bi(tags[59])],
    [bi("Cidade", "City"), bi(tags[60])],
    [bi("Chave", "Key"), key ? bi(key) : absent],
    [
      bi("Valor no código", "Encoded amount"),
      amount ? money(Number(amount)) : absent,
    ],
  ];
  report.fields.splice(0, 0, report.fields.pop());
  return report;
}
readers.set("pix", pix);
// Limit decoded pixels before the image decoder allocates a raster.
function dimensions(data) {
  const u = (i) => data.getUint16(i);
  if (
    data.getUint32(0) === 0x89504e47 &&
    data.getUint32(4) === 0x0d0a1a0a &&
    data.getUint32(12) === 0x49484452
  )
    return [data.getUint32(16), data.getUint32(20)];
  requireField(u(0) === 0xffd8);
  for (let i = 2; i + 9 < data.byteLength;) {
    const marker = u(i),
      len = u(i + 2);
    if ([0xffc0, 0xffc1, 0xffc2].includes(marker)) return [u(i + 7), u(i + 5)];
    requireField(marker >= 0xff00 && marker !== 0xffda && len >= 2);
    i += 2 + len;
  }
  throw Error();
}
async function readQR(file) {
  requireField(file && file.size <= 4194304);
  const [w, h] = dimensions(new DataView(await file.arrayBuffer()));
  requireField(w && h && Math.max(w, h) <= 4096 && w * h <= 4e6);
  const bitmap = await createImageBitmap(file, {
    resizeWidth: Math.min(w, 1280),
    resizeHeight: Math.max(1, Math.round((h * Math.min(w, 1280)) / w)),
  });
  const canvas = document.createElement("canvas");
  canvas.width = bitmap.width;
  canvas.height = bitmap.height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0);
  bitmap.close();
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const value = jsQR(pixels.data, pixels.width, pixels.height)?.data;
  requireField(
    value &&
      value.length <= 2048 &&
      (/^https?:\/\/\S+$/i.test(value) || value.startsWith("000201")),
  );
  return value;
}
