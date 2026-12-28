"use strict";
const mailRef = "https://www.rfc-editor.org/rfc/rfc8601.html";
const mailTrust = bi(
  "Confirme por outro canal. Authentication-Results só é confiável se veio do servidor do destinatário. Estes campos podem ser forjados.",
  "Confirm through another channel. Trust Authentication-Results only if supplied by the recipient’s server. These fields can be forged.",
);
function mailbox(s) {
  if (!s) return "";
  const angle = s.match(/^[^<>]*<([^<>]+)>$/);
  const parts = (angle ? angle[1] : s).trim().split("@");
  requireField(
    parts.length === 2 &&
      parts[0] &&
      !/[\s,<>]/.test(parts[0]) &&
      /^[\w.-]{1,253}$/.test(parts[1]),
  );
  return parts[1].toLowerCase();
}
function mail(raw) {
  requireField(raw.length <= 65536 && !raw.includes("\0"));
  const text = raw.replace(/\r\n?/g, "\n");
  const header = text.split("\n\n", 1)[0];
  requireField(header.length <= 32768);
  const lines = header.replace(/\n[ \t]+/g, " ").split("\n");
  requireField(
    lines.length <= 250 &&
      lines.every((l) => l.length <= 4096 && l.indexOf(":") > 0),
  );
  function values(name) {
    return lines
      .filter((l) => l.toLowerCase().startsWith(name + ":"))
      .map((l) => l.slice(name.length + 1).trim());
  }
  function single(name) {
    const v = values(name);
    requireField(v.length <= 1);
    return v[0];
  }
  const from = mailbox(single("from")),
    reply = mailbox(single("reply-to")),
    bounce = single("return-path");
  const path = bounce === "<>" ? "" : mailbox(bounce);
  requireField(from);
  const fields = [
    [bi("From"), bi(from)],
    [bi("Reply-To"), reply ? bi(reply) : bi("Ausente", "Absent")],
    [bi("Return-Path"), path ? bi(path) : absent],
  ];
  const items = [];
  const diff = reply && from !== reply;
  items.push(
    finding(
      "mail.reply",
      bi("Domínio de resposta", "Reply domain"),
      diff ? from + " → " + reply : from,
      bi(
        "Um domínio diferente pode desviar respostas ou indicar atendimento terceirizado.",
        "A different domain may redirect replies or belong to a support provider.",
      ),
      diff ? 25 : 0,
      mailRef,
      mailTrust,
    ),
  );
  items.push(
    finding(
      "mail.path",
      bi("Retorno de erros", "Bounce domain"),
      path && path !== from ? from + " → " + path : path || absent,
      bi(
        "Serviços de envio frequentemente usam um domínio próprio.",
        "Mail services often use a separate domain.",
      ),
      0,
      mailRef,
      mailTrust,
    ),
  );
  const auth = values("authentication-results");
  fields.push([
    bi("Servidor declarado", "Claimed server"),
    auth.length ? bi(auth[0].split(";")[0].slice(0, 100)) : absent,
  ]);
  for (const method of ["spf", "dkim", "dmarc"]) {
    const result =
      auth.length === 1
        ? auth[0]
            .split(";")
            .slice(1)
            .map((s) => s.trim().toLowerCase())
            .filter((s) => s.startsWith(method + "="))
            .map((s) => s.slice(method.length + 1).split(/\s/, 1)[0])
            .filter((s) =>
              /^(pass|fail|neutral|softfail|none|temperror|permerror|policy)$/.test(
                s,
              ),
            )
        : [];
    const value = result.length
      ? bi(result.slice(0, 5).join(", "))
      : bi("Ausente ou ambíguo", "Missing or ambiguous");
    fields.push([bi(method.toUpperCase()), value]);
    items.push(
      finding(
        "mail." + method,
        bi(method.toUpperCase()),
        value,
        bi(
          "Resultado declarado. Assinaturas e DNS não foram revalidados.",
          "Reported result only. Signatures and DNS were not rechecked.",
        ),
        0,
        mailRef,
        mailTrust,
        result.length ? "informativo" : "falhou",
      ),
    );
  }
  const atts = text
    .replace(/\n[ \t]+/g, " ")
    .split("\n")
    .filter(
      (l) =>
        /^content-disposition:\s*attachment\b/i.test(l) ||
        (/^content-disposition:/i.test(l) && /filename[=*]/i.test(l)),
    );
  for (const line of atts.slice(0, 20)) {
    const match = line.match(/\bfilename\*?="?([^";\r\n]{1,140})/i);
    fields.push([
      bi("Anexo declarado", "Reported attachment"),
      match
        ? bi(match[1].replace(/[\u202a-\u202e\u2066-\u2069]/g, ""))
        : absent,
    ]);
  }
  if (atts.length > 20)
    items.push(
      finding(
        "mail.limit",
        bi("Anexos", "Attachments"),
        "20+",
        bi("Limite da lista atingido.", "List limit reached."),
        0,
        mailRef,
        mailTrust,
        "falhou",
      ),
    );
  const r = localReport("mail", items, mailTrust);
  r.fields = fields;
  return r;
}
readers.set("mail", mail);
