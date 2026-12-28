"use strict";
const $ = (selector) => document.querySelector(selector);
const root = document.documentElement;
const demoOnly = root.dataset.mode !== "local";
let lang = "pt";
let current;
let active = false;
const copy = {
  headline: ["Esse link é golpe?", "Is this link a scam?"],
  lead: [
    "Descubra para onde o link leva e quais sinais merecem atenção antes de clicar.",
    "Find out where a link leads and what to look out for before you click.",
  ],
  preview: [
    "Explore três análises gravadas com dados fictícios. Esta página não recebe links para análise.",
    "Explore three recorded analyses with fictional data. This page does not accept links.",
  ],
  label: ["Endereço do site", "Website address"],
  placeholder: ["Cole ou digite o link aqui", "Paste or type a link here"],
  go: ["Analisar link", "Analyze link"],
  privacy: [
    "O DNS recebe os nomes consultados e o registro RDAP recebe o domínio. O site e os redirecionamentos veem seu IP e os respectivos caminhos e parâmetros. Evite links privados ou com códigos de acesso.",
    "DNS receives queried names and the RDAP registry receives the domain. Sites and redirects see your IP and their respective paths and queries. Avoid private links and access codes.",
  ],
  vt: [
    "VirusTotal ativo. O domínio pode ser compartilhado com a comunidade.",
    "VirusTotal enabled. The domain may be shared with the community.",
  ],
  try: ["Experimente um exemplo", "Try an example"],
  offline: [
    "Demonstrações sem consulta externa",
    "Demos without external lookups",
  ],
  bank: ["Mensagem de banco", "Bank message"],
  package: ["Entrega pendente", "Pending delivery"],
  library: ["Biblioteca digital", "Digital library"],
  warning: [
    "Nenhum resultado garante que o site é legítimo.",
    "No result guarantees that a site is legitimate.",
  ],
  light: ["Usar tema claro", "Use light theme"],
  dark: ["Usar tema escuro", "Use dark theme"],
  again: ["← Voltar", "← Back"],
  save: ["Baixar JSON", "Save JSON"],
  print: ["Imprimir", "Print"],
  loading: ["Verificando o endereço…", "Checking address…"],
  demo: ["Demonstração com dados fictícios", "Demo with fictional data"],
  local: ["Análise local", "Local analysis"],
  domain: [
    "O trecho sublinhado é o domínio registrável. Confira a grafia.",
    "The underlined part is the registrable domain. Check its spelling.",
  ],
  ip: ["O destino usa um IP.", "The destination uses an IP address."],
  signals: ["O que chamou atenção", "What stands out"],
  steps: ["Caminho do link", "Link route"],
  checks: ["Evidências técnicas", "Technical evidence"],
  hygiene: ["Configuração técnica", "Technical configuration"],
  detail: [
    "Estes itens não diminuem o risco de golpe.",
    "These checks do not reduce the scam risk.",
  ],
  done: ["verificações concluídas", "checks completed"],
  partial: ["Resultado parcial", "Partial result"],
  source: ["Fonte", "Source"],
  sinal: ["Sinal", "Signal"],
  ok: ["Verificado", "Checked"],
  informativo: ["Informativo", "Information"],
  falhou: ["Não foi possível verificar", "Could not verify"],
  high: ["Gravidade alta", "High severity"],
  medium: ["Gravidade média", "Medium severity"],
  low: ["Gravidade baixa", "Low severity"],
  url: [
    "Use um endereço público HTTP ou HTTPS válido.",
    "Enter a valid public HTTP or HTTPS address.",
  ],
  limit: [
    "Muitas consultas. Tente de novo em um minuto.",
    "Too many requests. Try again in a minute.",
  ],
  busy: [
    "Todas as análises estão ocupadas. Tente novamente em alguns segundos.",
    "All analysis slots are busy. Try again in a few seconds.",
  ],
  timeout: [
    "Tempo esgotado. Tente novamente em instantes.",
    "Request timed out. Try again shortly.",
  ],
  generic: [
    "Não foi possível concluir. Confira a conexão e tente de novo.",
    "Could not finish. Check your connection and retry.",
  ],
};
const t = (key) => copy[key][lang === "pt" ? 0 : 1];
function translate() {
  root.lang = lang === "pt" ? "pt-BR" : "en";
  document.querySelectorAll("[data-t]").forEach((el) => {
    el.textContent = t(el.dataset.t);
  });
  $("#lang").lang = lang === "pt" ? "en" : "pt-BR";
  $("#lang").textContent = lang === "pt" ? "EN" : "PT";
  $("#lang").ariaLabel = lang === "pt" ? "English" : "Português";
  $("#theme").ariaLabel = t(
    root.classList.contains("light") ? "dark" : "light",
  );
  $("#theme").title = $("#theme").ariaLabel;
  if (demoOnly) {
    $('[data-t="lead"]').textContent = t("preview");
  } else {
    $("#url").placeholder = t("placeholder");
    if (root.dataset.vt === "on") $("#provider").textContent = t("vt");
  }
  if (current) render(current, false);
  if (active) $("#status").textContent = t("loading");
  if ($("#error")?.dataset.reason)
    $("#error").textContent = t($("#error").dataset.reason);
}
function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
function domain(host, base) {
  const el = node("span");
  const i = host.lastIndexOf(base);
  if (i < 0) {
    el.textContent = host;
    return el;
  }
  el.append(host.slice(0, i), node("mark", base), host.slice(i + base.length));
  return el;
}
function explain(f, parent) {
  const ref = node("a", t("source"));
  ref.href = f.reference;
  ref.target = "_blank";
  ref.rel = "noopener noreferrer";
  const more = node("p", f.recommendation[lang] + " ");
  more.append(ref);
  parent.append(
    node("p", f.evidence[lang], "evidence"),
    node("p", f.explanation[lang]),
    more,
  );
}
function render(data, focus = true) {
  current = data;
  $("#start").hidden = true;
  $("#report").hidden = false;
  const out = $("#result");
  out.replaceChildren();
  out.dataset.level = data.verdict;
  const title = node("h1", data.label[lang]);
  title.tabIndex = -1;
  const host = node("p", "", "host");
  host.append(domain(data.host, data.domain));
  out.append(
    node("p", t(data.demo ? "demo" : "local"), "kicker"),
    title,
    node("p", data.action[lang], "advice"),
    host,
    node(
      "p",
      t(data.findings.some((f) => f.id === "ip") ? "ip" : "domain"),
      "kicker",
    ),
  );
  const signals = data.findings
    .filter((f) => f.weight > 0)
    .sort((a, b) => b.weight - a.weight);
  if (signals.length) out.append(node("h2", t("signals")));
  for (const f of signals) {
    const row = node("section", "", "signal");
    const col = node("div");
    col.append(
      node("h3", f.title[lang]),
      node("small", t(f.severity) + " · +" + f.weight + " · " + f.id),
    );
    const info = node("div");
    explain(f, info);
    row.append(col, info);
    out.append(row);
  }
  if (data.chain.length) {
    out.append(node("h2", t("steps")));
    const steps = node("ol", "", "hops");
    for (const hop of data.chain) {
      const li = node("li", "", "hop");
      li.append(
        node("strong", hop.status + " "),
        domain(hop.origin, hop.domain),
      );
      steps.append(li);
    }
    out.append(steps);
  }
  const cov = data.coverage;
  const box = node("div", "", "coverage");
  box.append(
    node(
      "strong",
      (cov.failed.length ? t("partial") + " · " : "") +
        cov.completed +
        "/" +
        cov.total +
        " " +
        t("done"),
    ),
  );
  const failures = new Map();
  for (const f of data.findings.filter((f) => f.state === "falhou")) {
    const reason = f.evidence[lang];
    failures.set(reason, [...(failures.get(reason) || []), f.title[lang]]);
  }
  for (const [reason, names] of failures) {
    box.append(node("p", names.join(", ") + " — " + reason));
  }
  out.append(box);
  for (const hygiene of [false, true]) {
    out.append(node("h2", t(hygiene ? "hygiene" : "checks")));
    if (hygiene) out.append(node("p", t("detail"), "kicker"));
    for (const f of data.findings.filter(
      (f) => (f.category === "hygiene") === hygiene && !f.weight,
    )) {
      const item = node("details");
      item.append(
        node(
          "summary",
          f.title[lang] + " · " + t(f.state) + " · " + f.id + " (+0)",
        ),
      );
      explain(f, item);
      out.append(item);
    }
  }
  if (focus) {
    title.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}
async function request(index) {
  if (active) return;
  active = true;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 13000);
  const error = $("#error") || $("#status");
  error.textContent = "";
  error.dataset.reason = "";
  $("#status").textContent = t("loading");
  const buttons = document.querySelectorAll("#start button");
  buttons.forEach((b) => (b.disabled = true));
  const demo = index !== undefined;
  let reason;
  try {
    if (!demo && demoOnly) throw Error();
    const response = await fetch(
      demo ? "static/demos.json" : "/api/v1/analises",
      {
        signal: controller.signal,
        credentials: "omit",
        ...(demo
          ? {}
          : {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ url: $("#url").value }),
            }),
      },
    );
    const data = await response.json();
    if (!response.ok) {
      reason = ["url", "limit", "busy"].includes(data.error?.code)
        ? data.error.code
        : "generic";
      throw Error();
    }
    if ($("#url")) $("#url").value = "";
    render(demo ? data[index] : data);
  } catch {
    reason = controller.signal.aborted ? "timeout" : reason || "generic";
  } finally {
    clearTimeout(timer);
    active = false;
    buttons.forEach((b) => (b.disabled = false));
    $("#status").textContent = "";
    if (reason) {
      error.dataset.reason = reason;
      error.textContent = t(reason);
      $("#url")?.focus();
    }
  }
}
$("#analyze")?.addEventListener("submit", (event) => {
  event.preventDefault();
  request();
});
document
  .querySelectorAll("[data-demo]")
  .forEach((b) => (b.onclick = () => request(Number(b.dataset.demo))));
$("#back").onclick = () => {
  current = null;
  $("#report").hidden = true;
  $("#result").replaceChildren();
  $("#start").hidden = false;
  ($("#url") || $("[data-demo]")).focus();
};
$("#theme").onclick = () => {
  root.classList.toggle("light");
  $("#theme").ariaLabel = t(
    root.classList.contains("light") ? "dark" : "light",
  );
  $("#theme").title = $("#theme").ariaLabel;
};
$("#lang").onclick = () => {
  lang = lang === "pt" ? "en" : "pt";
  translate();
};
$("#save").onclick = () => {
  const link = node("a");
  link.download = "verificarsite.json";
  link.href = URL.createObjectURL(
    new Blob([JSON.stringify(current, null, 2)], { type: "application/json" }),
  );
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
let collapsed = [];
window.addEventListener("beforeprint", () => {
  collapsed = Array.from(document.querySelectorAll("details:not([open])"));
  collapsed.forEach((el) => (el.open = true));
});
window.addEventListener("afterprint", () =>
  collapsed.forEach((el) => (el.open = false)),
);
$("#print").onclick = () => window.print();
translate();
