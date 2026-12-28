"use strict";
const $ = (selector) => document.querySelector(selector);
const root = document.documentElement;
const demoOnly = root.dataset.mode !== "local";
let lang = root.lang === "en" ? "en" : "pt";
const assets = new URL(".", document.currentScript.src);
const home = new URL("../", assets);
const modules = new Map();
function loadFile(file) {
  if (!modules.has(file)) {
    const script = document.createElement("script");
    script.src = new URL(file, assets);
    modules.set(
      file,
      new Promise((resolve, reject) => {
        script.onload = () => resolve();
        script.onerror = () => {
          modules.delete(file);
          script.remove();
          reject(Error());
        };
        document.head.append(script);
      }),
    );
  }
  return modules.get(file);
}
async function loadLexical() {
  await loadFile("catalog.js");
  await loadFile("lexical.js");
}
function safeSummary(data) {
  const lines = ["VerificarSite · " + data.label[lang]];
  if (
    ["url", "message", undefined].includes(data.kind) &&
    data.scope !== "dns" &&
    data.findings.some((f) => f.weight)
  ) {
    let d = data.domain;
    if (!d && data.links?.length) {
      for (const v of data.links) {
        try {
          const parsed = lexical(v);
          if (parsed.score) {
            d = parsed.domain;
            break;
          }
        } catch {
          continue;
        }
      }
    }
    if (d && /^[a-z0-9.-]+$/.test(d) && !/[0-9]{5}/.test(d)) {
      if (typeof catalog !== "undefined") d = registrationNameForShare(d);
      else d = "";
      if (d) lines.push(d.replaceAll(".", "[.]"));
    }
  }
  lines.push(
    bi(
      "Confira pelo app oficial antes de agir. Não use o contato recebido.",
      "Verify in the official app first. Do not use the supplied contact.",
    )[lang],
  );
  return lines.join("\n");
}
function registrationNameForShare(d) {
  const privateZone = catalog.private.some(
    (s) => d.endsWith("." + s) || d.endsWith("." + s.replace(/^\*\./, "")),
  );
  return privateZone ? "" : d;
}
function shareButton(data) {
  const box = node("div", "", "share");
  const button = node(
    "button",
    bi("Compartilhar resumo", "Share summary")[lang],
    "sharebtn",
  );
  button.id = "share";
  box.append(button);
  button.onclick = async () => {
    const text = safeSummary(data);
    if (navigator.share) {
      try {
        await navigator.share({ text });
        return;
      } catch (err) {
        if (err.name === "AbortError") return;
      }
    }
    const area = node("textarea");
    area.readOnly = true;
    area.rows = 5;
    area.value = text;
    area.ariaLabel = bi("Copiar resumo", "Copy summary")[lang];
    box.replaceChildren(area);
    area.focus();
    area.select();
  };
  return box;
}

let current;
let active = false;
const copy = {
  practice: ["Golpe ou legítimo?", "Scam or legitimate?"],
  lessons: ["Treine com 20 casos →", "Try 20 scenarios →"],
  offlineMode: ["Preparar uso offline", "Prepare offline access"],
  similar: ["Minha marca · DNS", "My brand · DNS"],
  owner: [
    "Ao analisar, confirmo que administro este domínio. O DNS receberá até três variações. Nenhum site será aberto.",
    "By analyzing I confirm I manage this domain. DNS will receive up to three variants. No site will be opened.",
  ],
  loadmail: ["Abrir .eml", "Open .eml"],
  mail: ["E-mail", "Email"],
  boleto: ["Boleto", "Payment slip"],
  pix: ["Pix", "Pix"],
  qr: ["Ler QR", "Read QR"],
  qrError: [
    "Escolha um PNG ou JPEG com QR de link ou Pix, até 4 MiB e 4 MP.",
    "Choose a PNG or JPEG with a URL or Pix QR, up to 4 MiB and 4 MP.",
  ],
  kind: ["Tipo", "Type"],
  auto: ["Automático", "Automatic"],
  link: ["Link", "Link"],
  message: ["Mensagem", "Message"],
  detected: ["Detectado", "Detected"],
  private: [
    "O texto fica neste navegador. Confira os links antes de analisar cada um.",
    "Text stays in this browser. Review each link before analysis.",
  ],
  invalid: [
    "Confira o tipo, o formato e o tamanho da entrada.",
    "Check the input type, format and length.",
  ],
  pick: ["Revisar link", "Review link"],
  browser: ["Análise no navegador", "In-browser analysis"],
  headline: ["Esse link é golpe?", "Is this link a scam?"],
  lead: [
    "Descubra para onde o link leva e quais sinais merecem atenção antes de clicar.",
    "Find out where a link leads and what to look out for before you click.",
  ],
  preview: [
    "Confira links, mensagens e cobranças antes de agir. A consulta de idade e DNS é opcional.",
    "Check links, messages and payment requests before acting. Age and DNS checks are optional.",
  ],
  label: ["Conteúdo para análise", "Content to analyze"],
  placeholder: [
    "Link, mensagem, Pix ou boleto",
    "Link, message, Pix or payment slip",
  ],
  go: ["Analisar", "Analyze"],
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
  $("#lang").ariaLabel = lang === "pt" ? "EN · English" : "PT · Português";
  $("#theme").ariaLabel = t(
    root.classList.contains("light") ? "dark" : "light",
  );
  $("#theme").title = $("#theme").ariaLabel;
  if (demoOnly) {
    if ($('[data-t="lead"]')) $('[data-t="lead"]').textContent = t("preview");
  } else {
    $("#url").placeholder = t("placeholder");
    if (root.dataset.vt === "on") $("#provider").textContent = t("vt");
  }
  detect();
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
    ...(f.evidence[lang] === f.explanation[lang]
      ? []
      : [node("p", f.evidence[lang], "evidence")]),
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
  out.dataset.scope = data.scope;
  const title = node("h1", data.label[lang]);
  title.tabIndex = -1;
  const main = data.findings
    .filter((f) => f.weight)
    .sort((a, b) => b.weight - a.weight)[0];
  const why = main
    ? [
        "parcel",
        "lock",
        "support",
        "jobs",
        "relative",
        "traffic",
        "returns",
        "prize",
        "center",
      ].includes(main.id)
      ? main.explanation[lang]
      : main.id === "brand" && data.host
        ? bi(
            "O domínio não é " + main.evidence.pt.split(" ≠ ").at(-1) + ".",
            "The domain is not " + main.evidence.en.split(" ≠ ").at(-1) + ".",
          )[lang]
        : main.title[lang]
    : "";
  const reason = node("p", why, "reason");
  reason.id = "reason";
  const host = node("p", "", "host");
  if (data.host) host.append(domain(data.host, data.domain));
  out.append(
    node(
      "p",
      t(data.kind ? "browser" : data.demo ? "demo" : "local"),
      "kicker",
    ),
    title,
    reason,
    node("p", data.action[lang], "advice"),
    ...(data.host
      ? [
          host,
          node(
            "p",
            t(data.findings.some((f) => f.id === "ip") ? "ip" : "domain"),
            "kicker",
          ),
        ]
      : []),
  );
  if (demoOnly && data.kind === "url" && data.scope === "text")
    offerLookup(data, out);
  if (data.scope === "metadata") {
    for (const f of data.findings.filter((x) =>
      ["registration", "dns"].includes(x.id),
    ))
      out.append(node("p", f.title[lang] + " · " + f.evidence[lang], "fact"));
  }
  if (data.official) {
    const { source, brand, verified } = data.official;
    const ref = node("a", new URL(source).hostname);
    ref.href = source;
    ref.rel = "noreferrer";
    ref.target = "_blank";
    const line = node(
      "p",
      brand +
        " · " +
        (lang === "pt" ? "Catálogo conferido em " : "Catalogue reviewed on ") +
        verified +
        " · ",
    );
    line.append(ref);
    out.append(line);
  }
  if (data.contacts?.length)
    out.append(
      node(
        "p",
        (lang === "pt"
          ? "Não use estes contatos da mensagem — "
          : "Do not use these contacts — ") + data.contacts.join(" · "),
        "advice",
      ),
    );
  if (data.fields)
    for (const [key, value] of data.fields) {
      const row = node("p", "", "fact");
      row.append(node("span", key[lang]), node("strong", value[lang]));
      out.append(row);
    }
  for (const url of data.links || []) {
    const b = node("button", t("pick") + " · " + url, "pick");
    b.onclick = () => {
      reset();
      $("#url").value = url;
      $("#kind").value = "url";
      detect();
    };
    out.append(b);
  }
  if (!data.demo) out.append(shareButton(data));
  const signals = data.findings
    .filter((f) => f.weight > 0)
    .sort((a, b) => b.weight - a.weight);
  if (signals.length) out.append(node("h2", t("signals")));
  for (const f of signals) {
    const row = node("section", "", "signal");
    const col = node("div");
    col.append(
      node("h3", f.title[lang]),
      node("small", t(f.severity) + " · +" + f.weight),
    );
    const info = node("div");
    explain(f, info);
    row.append(col, info);
    out.append(row);
  }
  if (signals.length && !data.demo) kit(data, signals, out);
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
        (data.kind
          ? (data.scope === "code"
              ? bi(
                  "Só estrutura e dígitos. Beneficiário não verificado.",
                  "Structure and digits only. Recipient unverified.",
                )
              : bi(
                  "Só texto. Site, redirecionamentos e remetente não verificados.",
                  "Text only. Site, redirects and sender unverified.",
                ))[lang]
          : cov.completed + "/" + cov.total + " " + t("done")),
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
  for (const hygiene of data.kind ? [false] : [false, true]) {
    out.append(node("h2", t(hygiene ? "hygiene" : "checks")));
    if (hygiene) out.append(node("p", t("detail"), "kicker"));
    for (const f of data.findings.filter(
      (f) => (f.category === "hygiene") === hygiene && !f.weight,
    )) {
      const item = node("details");
      item.append(node("summary", f.title[lang] + " · " + t(f.state)));
      explain(f, item);
      out.append(item);
    }
  }
  if (focus) {
    title.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}
async function request(index, brand = false) {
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
      demo
        ? new URL("demos.json", assets)
        : brand
          ? "/api/v1/marca"
          : "/api/v1/analises",
      {
        signal: controller.signal,
        credentials: "omit",
        ...(demo
          ? {}
          : {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                url: $("#url").value,
                ...(brand ? { owner: true } : {}),
              }),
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
const field = $("#url"),
  kind = $("#kind");
function classify(raw) {
  if (kind.value !== "auto") return kind.value;
  if (!raw) return "url";
  if (
    /^(?:from|received|return-path|authentication-results|subject|delivered-to):/im.test(
      raw,
    ) &&
    /^from:/im.test(raw)
  )
    return "mail";
  if (/^[\d. -]{40,100}$/.test(raw)) return "boleto";
  if (raw.startsWith("000201")) return "pix";
  return !/\s/.test(raw) && /^(?:https?:\/\/|[^/@]+\.)/iu.test(raw)
    ? "url"
    : "message";
}
function detect() {
  const raw = field.value.trim(),
    k = classify(raw);
  field.rows = raw && k !== "url" ? 4 : 1;
  field.placeholder = t("placeholder");
  $("#detected").textContent = raw
    ? t("detected") + " · " + t(k === "url" ? "link" : k)
    : "";
  $("#privacy span").textContent = t(
    k === "similar"
      ? "owner"
      : !demoOnly && k === "url"
        ? "privacy"
        : "private",
  );
  $("#provider").hidden = k !== "url";
  return k;
}
function invalid(code = "invalid") {
  $("#error").dataset.reason = code;
  $("#error").textContent = t(code);
  field.focus();
}
async function analyzeInput() {
  if (active) return;
  const raw = field.value.trim(),
    k = detect();
  $("#error").textContent = "";
  $("#error").dataset.reason = "";
  if (!raw || field.value.length > 65536) return invalid();
  if (k === "similar" && !demoOnly) return request(undefined, true);
  if (k === "url") {
    if (
      raw.length > 2048 ||
      /\s/.test(raw) ||
      (!/^https?:\/\//i.test(raw) && raw.includes("@"))
    )
      return invalid("url");
    if (!demoOnly) return request();
  }
  try {
    if (k === "url" || k === "message") {
      if (k === "message" && raw.length > 32000) return invalid();
      if (!readers.has("url")) {
        active = true;
        $("#status").textContent = t("loading");
        try {
          await loadLexical();
        } finally {
          active = false;
          $("#status").textContent = "";
        }
        if (raw !== field.value.trim() || k !== detect() || $("#start").hidden)
          return;
      }
    }
    const report = readers.get(k)(raw);
    field.value = "";
    render(report);
  } catch {
    invalid();
  }
}
field.oninput = kind.onchange = detect;
field.onkeydown = (e) => {
  if (
    e.key === "Enter" &&
    !e.isComposing &&
    !e.shiftKey &&
    (detect() === "url" || e.ctrlKey)
  ) {
    e.preventDefault();
    analyzeInput();
  }
};
$("#submit").onclick = analyzeInput;
document
  .querySelectorAll("[data-demo]")
  .forEach((b) => (b.onclick = () => request(Number(b.dataset.demo))));
$("#back").onclick = reset;
function reset() {
  field.value = "";
  kind.value = root.dataset.tool === "quiz" ? "auto" : root.dataset.tool;
  detect();
  current = null;
  $("#report").hidden = true;
  $("#result").replaceChildren();
  $("#start").hidden = false;
  ($("#url") || $("[data-demo]")).focus();
}
$("#theme").onclick = () => {
  root.classList.toggle("light");
  $("#theme").ariaLabel = t(
    root.classList.contains("light") ? "dark" : "light",
  );
  $("#theme").title = $("#theme").ariaLabel;
};
$("#lang").onclick = () => {
  if (demoOnly && !current && !field.value && $("#game").hidden) {
    const alt = document.querySelector(
      'link[hreflang="' + (lang === "pt" ? "en" : "pt-BR") + '"]',
    );
    location.assign(
      new URL(
        new URL(alt.href).pathname.replace(/^\/VerificarSite\//, ""),
        home,
      ),
    );
    return;
  }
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
if (root.dataset.tool !== "quiz") kind.value = root.dataset.tool;
translate();
$("#image").onclick = () => $("#qr").click();
$("#qr").onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = "";
  try {
    await loadFile("jsqr.min.js");
    const raw = await readQR(file);
    field.value = raw;
    kind.value = "auto";
    $("#error").textContent = "";
    $("#error").dataset.reason = "";
    detect();
    field.focus();
  } catch {
    invalid("qrError");
  }
};
$("#openMail").onclick = () => $("#eml").click();
$("#eml").onchange = async (event) => {
  const f = event.target.files[0];
  event.target.value = "";
  try {
    requireField(f && f.size <= 65536 && /\.eml$/i.test(f.name));
    const text = await f.text();
    requireField(text.length > 0);
    const normalized = text.replace(/\r\n?/g, "\n");
    const header = normalized.split("\n\n", 1)[0];
    requireField(header.length <= 32768 && /^from:/im.test(header));
    const attachments = normalized
      .slice(header.length)
      .replace(/\n[ \t]+/g, " ")
      .split("\n")
      .filter((l) => /^content-disposition:/i.test(l));
    field.value = [header, "", ...attachments].join("\n");
    kind.value = "mail";
    detect();
    $("#error").textContent = "";
    $("#error").dataset.reason = "";
    field.focus();
  } catch {
    invalid();
  }
};

function kit(data, signals, out) {
  const choose = (pt, en) => (lang === "pt" ? pt : en);
  const box = node("details");
  box.append(node("summary", choose("Preparar denúncia", "Prepare a report")));
  const addr = data.findings.find((f) => f.id === "abuse");
  box.append(
    node(
      "p",
      choose(
        "Confirme o contato de abuso no RDAP. ",
        "Verify the abuse contact in RDAP. ",
      ) +
        (addr?.evidence[lang] ||
          choose("Contato indisponível.", "Contact unavailable.")),
    ),
  );
  const guide = node(
    "a",
    choose("Como notificar o CERT.br", "CERT.br reporting guide"),
  );
  guide.href = "https://cert.br/docs/notificacoes/";
  guide.target = "_blank";
  guide.rel = "noopener noreferrer";
  box.append(
    guide,
    node(
      "p",
      choose(
        "Se houve pagamento, avise o banco pelo aplicativo oficial. Denuncie também na plataforma que recebeu a mensagem.",
        "If you paid, contact your bank through its official app. Report the message in the receiving platform too.",
      ),
    ),
  );
  const label = node(
    "label",
    choose(
      "Revise e copie. Nada será enviado.",
      "Review and copy. Nothing will be sent.",
    ),
  );
  label.htmlFor = "draft";
  const draft = node("textarea");
  draft.id = "draft";
  draft.rows = 7;
  draft.maxLength = 4096;
  draft.spellcheck = false;
  draft.autocomplete = "off";
  draft.value = [
    choose(
      "Solicito revisão de uma possível fraude.",
      "Please review a possible scam.",
    ),
    data.host || data.kind,
    ...signals
      .slice(0, 10)
      .map(
        (f) =>
          f.id +
          " · " +
          f.title[lang] +
          (data.kind
            ? ""
            : " · " + f.evidence[lang].replace(/[\r\n]/g, " ").slice(0, 140)),
      ),
    choose(
      "Estes indícios não comprovam fraude.",
      "These findings do not prove fraud.",
    ),
  ].join("\n");
  box.append(label, draft);
  out.append(box);
}

if (demoOnly) {
  const input = $('meta[name="incoming"]');
  if (input) {
    const value = new TextDecoder().decode(
      Uint8Array.from(atob(input.content), (c) => c.charCodeAt(0)),
    );
    input.remove();
    history.replaceState(null, "", home.pathname);
    field.value = value;
    detect();
    field.focus();
  }
  if ("serviceWorker" in navigator) {
    const ready = navigator.serviceWorker
      .register(new URL("sw.js", home), {
        scope: home.pathname,
        updateViaCache: "none",
      })
      .then(() => navigator.serviceWorker.ready);
    ready
      .then(() => {
        root.dataset.installed = "true";
      })
      .catch(() => {
        root.dataset.installed = "false";
      });
    async function prepare() {
      try {
        const registration = await ready;
        await new Promise((resolve, reject) => {
          const channel = new MessageChannel();
          const timer = setTimeout(() => {
            channel.port1.close();
            reject(Error());
          }, 15000);
          channel.port1.onmessage = ({ data }) => {
            clearTimeout(timer);
            channel.port1.close();
            if (data === true) resolve();
            else reject(Error());
          };
          registration.active.postMessage("prepare", [channel.port2]);
        });
        $("#ready").textContent = bi(
          "Pronto para uso offline neste dispositivo.",
          "Ready for offline use on this device.",
        )[lang];
      } catch {
        $("#ready").textContent = t("generic");
      }
    }
    $("#offline").onclick = prepare;
    window.addEventListener("appinstalled", prepare);
    if (matchMedia("(display-mode: standalone)").matches) prepare();
  } else $("#offline").hidden = true;
}
