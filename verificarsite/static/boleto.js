"use strict";
const feb =
  "https://portal.febraban.org.br/pagina/3425/33/pt-br/layout-febraban";
const bankSpec =
  "https://www.bb.com.br/docs/pub/emp/empl/dwn/Doc5175Bloqueto.pdf";
const banks = {
  "001": "Banco do Brasil",
  "033": "Santander",
  104: "Caixa Econômica Federal",
  237: "Bradesco",
  260: "Nu Pagamentos",
  341: "Itaú",
  "077": "Banco Inter",
  748: "Sicredi",
  756: "Sicoob",
};
function mod10(digits) {
  let total = 0;
  for (const [i, c] of Array.from(digits).reverse().entries()) {
    const n = Number(c) * (i % 2 ? 1 : 2);
    total += n > 9 ? n - 9 : n;
  }
  return (10 - (total % 10)) % 10;
}
function mod11(digits, bank = false) {
  const sum = Array.from(digits)
    .reverse()
    .reduce((s, c, i) => s + Number(c) * (2 + (i % 8)), 0);
  const r = sum % 11;
  return r <= 1 ? Number(bank) : 11 - r;
}
function due(factor) {
  if (factor < 1000) return absent;
  function date(ms) {
    return new Date(ms)
      .toISOString()
      .slice(0, 10)
      .split("-")
      .reverse()
      .join("/");
  }
  const next = date(Date.UTC(2025, 1, 22 + factor - 1000)),
    old = date(Date.UTC(1997, 9, 7 + factor));
  return bi(
    next + " ou " + old + " (ciclo anterior)",
    next + " or " + old + " (previous cycle)",
  );
}
function boleto(raw) {
  const line = raw.replace(/[ .-]/g, "");
  requireField(raw.length <= 100 && /^\d{47,48}$/.test(line));
  const bank = line.length === 47,
    wrong = [],
    fields = [];
  let amount;
  function check(s, dv, expected) {
    if (Number(dv) !== expected) wrong.push(s);
  }
  if (bank) {
    requireField(line[3] === "9" && line.slice(0, 3) !== "000");
    for (const [i, [start, end]] of [
      [0, 9],
      [10, 20],
      [21, 31],
    ].entries())
      check(i + 1, line[end], mod10(line.slice(start, end)));
    const data =
      line.slice(0, 4) +
      line.slice(33) +
      line.slice(4, 9) +
      line.slice(10, 20) +
      line.slice(21, 31);
    check("DV", line[32], mod11(data, true));
    const code = line.slice(0, 3);
    fields.push(
      [
        bi("Banco", "Bank"),
        bi([code, banks[code]].filter(Boolean).join(" · ")),
      ],
      [
        bi(
          "Possíveis vencimentos (dia/mês/ano)",
          "Possible dates (DD/MM/YYYY)",
        ),
        due(+line.slice(33, 37)),
      ],
    );
    amount = +line.slice(37) / 100;
  } else {
    requireField(/^8[12345679][6789]/.test(line));
    const fn = Number(line[2]) < 8 ? mod10 : mod11;
    let data = "";
    for (let i = 0; i < 4; i++) {
      const block = line.slice(i * 12, i * 12 + 11);
      data += block;
      check(i + 1, line[i * 12 + 11], fn(block));
    }
    check("DV", data[3], fn(data.slice(0, 3) + data.slice(4)));
    fields.push([
      bi("Arrecadação", "Collection"),
      bi(
        "Segmento " + line[1] + ". Banco e vencimento não padronizados.",
        "Segment " + line[1] + ". No standard bank or date field.",
      ),
    ]);
    if ("68".includes(data[2])) amount = +data.slice(4, 15) / 100;
    else
      fields.push([
        bi("Referência sem valor em reais", "Reference, not a BRL amount"),
        bi(data.slice(4, 15)),
      ]);
  }
  if (amount !== undefined)
    fields.push([
      bi("Valor declarado", "Declared amount"),
      amount ? money(amount) : absent,
    ]);
  const ok = !wrong.length;
  const items = [
    finding(
      "boleto.dv",
      bi("Dígitos verificadores", "Check digits"),
      ok
        ? bi("Conferem", "Match")
        : bi(
            "Divergência em " + wrong.join(", "),
            "Mismatch in " + wrong.join(", "),
          ),
      bi(
        "A verificação detecta erros de digitação. Não identifica o beneficiário.",
        "Check digits detect typing errors. They cannot identify the recipient.",
      ),
      ok ? 0 : 40,
      bank ? bankSpec : feb,
      verifyPay,
      ok ? "ok" : "sinal",
    ),
  ];
  const result = localReport(
    "boleto",
    items,
    ok
      ? bi(
          "Os dígitos conferem. Compare beneficiário, valor e vencimento no aplicativo do banco. A linha não prova autenticidade.",
          "Digits match. Check recipient, amount and date in your banking app. A valid line cannot prove authenticity.",
        )
      : bi(
          "Não pague. Confira os dígitos divergentes com o emissor.",
          "Do not pay. Check mismatches with the issuer.",
        ),
  );
  if (amount !== undefined) fields.unshift(fields.pop());
  fields.unshift([
    bi("Beneficiário", "Recipient"),
    bi("Confira no banco", "Check with your bank"),
  ]);
  result.fields = fields;
  return result;
}
readers.set("boleto", boleto);
