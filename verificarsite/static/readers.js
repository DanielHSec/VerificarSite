"use strict";
const bi = (pt, en = pt) => ({ pt, en });
const advice = bi(
  "Confira pelo aplicativo oficial, sem usar os contatos da mensagem.",
  "Verify in the official app without using the contacts in the message.",
);
const anti = "https://cartilha.cert.br/fasciculos/golpes/";
const readers = new Map();
function finding(
  id,
  title,
  evidence,
  explanation,
  weight = 0,
  reference = anti,
  recommendation = advice,
  state = weight ? "sinal" : "informativo",
) {
  return {
    id,
    title,
    evidence: typeof evidence === "string" ? bi(evidence) : evidence,
    explanation,
    weight,
    reference,
    recommendation,
    state,
    severity:
      weight >= 60 ? "high" : weight >= 20 ? "medium" : weight ? "low" : "info",
  };
}
function localReport(kind, findings, action = advice, links = []) {
  const score = findings.reduce((s, f) => s + f.weight, 0);
  const failed = findings.filter((f) => f.state === "falhou").map((f) => f.id);
  const verdict = score >= 60 ? "high" : score ? "attention" : "unknown";
  const payment = ["pix", "boleto"].includes(kind);
  const label = {
    high: bi("Risco alto", "High risk"),
    attention: bi("Atenção", "Caution"),
    clear: bi("Nenhum sinal relevante encontrado", "No relevant signs found"),
    unknown: payment
      ? bi(
          "Código íntegro. Confira quem vai receber",
          "Code intact. Check the recipient",
        )
      : kind === "url"
        ? bi(
            "Não dá para confirmar só pelo endereço",
            "The address alone is not enough",
          )
        : bi(
            "Não dá para confirmar só pelo texto",
            "Text alone cannot confirm this",
          ),
  }[verdict];
  return {
    schema_version: "tools-2.0",
    scope: payment ? "code" : "text",
    official: null,
    kind,
    score,
    action,
    verdict,
    label,
    links,
    coverage: {
      total: findings.length,
      completed: findings.length - failed.length,
      failed,
    },
    findings: findings.map((f) => ({ category: kind, ...f })),
    chain: [],
  };
}
function message(raw) {
  if (raw.length > 32000) throw Error();
  const out = [];
  const rules = [
    [
      "urgency",
      /\b(urgente?|agora|hoje|imediatamente|immediately|now|today|minutos?|minutes?)\b/i,
      bi("Urgência", "Urgency"),
      bi(
        "Prazos curtos reduzem o tempo para conferir a história.",
        "Short deadlines leave less time to check the story.",
      ),
      10,
    ],
    [
      "pressure",
      /\b(bloquead[oa]|cancelad[oa]|suspens[ao]|bloqueio|perder|blocked|suspended|cancelled|lose)\b/i,
      bi("Pressão", "Pressure"),
      bi(
        "A ameaça de perda pode induzir uma decisão precipitada.",
        "Threats of loss can push you to act too quickly.",
      ),
      15,
    ],
    [
      "secrets",
      /\b(cpf|senha|token|cvv|cartão|password|passcode|código de (?:acesso|segurança|verificação)|verification code|credit card)\b/i,
      bi("Possível pedido de dados", "Possible request for data"),
      bi(
        "A menção a credenciais merece revisão. Um aviso preventivo também pode usar essas palavras.",
        "Review mentions of credentials. A reminder may also use these words.",
      ),
      25,
    ],
    [
      "payment",
      /\b(pague|pix|boleto|depósito|transfira|pagamento|transfer|pay|payment)\b/i,
      bi("Possível cobrança", "Possible payment request"),
      bi(
        "Verifique quem receberia o dinheiro antes de pagar.",
        "Confirm who would receive the money before paying.",
      ),
      15,
    ],
  ];
  for (const [id, re, title, why, weight] of rules) {
    const m = raw.match(re);
    if (m) out.push(finding(id, title, m[0], why, weight));
  }
  const urls = new Set();
  for (const token of raw.split(/[\s<>"']+/)) {
    if (token.length > 2050) continue;
    let s = token.replace(/^[([{]+/, "").replace(/[.,!?:;)\]}]+$/, "");
    if (
      !/^(?:https?:\/\/|[\p{L}\d-]+\.[\p{L}\d-]+)/iu.test(s) ||
      s.length > 2048
    )
      continue;
    try {
      const u = new URL(/^https?:/i.test(s) ? s : "https://" + s);
      if (u.hostname.includes(".")) urls.add(s);
    } catch {
      continue;
    }
    if (urls.size > 80) throw Error();
  }
  out.push(
    finding(
      "links",
      bi("Links encontrados", "Links found"),
      urls.size > 10 ? "10+" : String(urls.size),
      bi(
        "A lista mostra até dez endereços distintos. Selecione um para revisá-lo antes da análise.",
        "Up to ten distinct links are shown. Select one to review it before analysis.",
      ),
      0,
      anti,
      advice,
      urls.size > 10 ? "falhou" : "informativo",
    ),
  );
  let strongest = 0;
  const hits = [];
  for (const url of urls) {
    try {
      const checked = lexical(url);
      if (checked.score) {
        strongest = Math.max(strongest, checked.score);
        hits.push(...checked.findings.filter((f) => f.weight));
      }
    } catch {
      out.push(
        finding(
          "unread",
          bi("Endereço incompleto", "Incomplete address"),
          bi("Leitura indisponível", "Cannot parse"),
          advice,
          0,
          anti,
          advice,
          "falhou",
        ),
      );
    }
  }
  if (hits.length) {
    const top = hits.sort((a, b) => b.weight - a.weight)[0];
    out.push(
      finding(
        "link",
        top.title,
        bi(
          ...["pt", "en"].map((lang) =>
            hits.map((f) => f.evidence[lang]).join(" · "),
          ),
        ),
        top.explanation,
        strongest,
        top.reference,
        top.recommendation,
      ),
    );
  }
  return localReport("message", out, advice, Array.from(urls).slice(0, 10));
}
readers.set("message", message);
