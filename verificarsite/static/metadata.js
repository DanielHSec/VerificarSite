"use strict";
// Only the public, registry-level name can cross the network boundary.
let cooldown = 0;
function registrationName(host) {
  const registry = new Set(suffixes);
  for (const entry of catalog.private) registry.delete(entry);
  const d = registrable(host, registry);
  if (!d.includes(".") || registry.has(d) || !/^[a-z0-9.-]+$/.test(d))
    return "";
  const labels = d.split(".");
  if (registry.has("*." + labels.slice(1).join(".")) && !registry.has("!" + d))
    return "";
  return d;
}
async function limitedJSON(url, signal) {
  const response = await fetch(url, {
    signal,
    credentials: "omit",
    referrerPolicy: "no-referrer",
    redirect: "error",
    cache: "no-store",
  });
  if (response.status === 429) throw Error("429");
  requireField(response.ok && response.body);
  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let bytes = 0,
    body = "";
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      bytes += value.length;
      requireField(bytes <= 262144);
      body += decoder.decode(value, { stream: true });
    }
    return JSON.parse(body + decoder.decode());
  } finally {
    await reader.cancel();
  }
}
async function metadata(d, base, isAge, signal) {
  const title = isAge
    ? catalog.rules.registration.title
    : bi("DNS público (A)", "Public DNS (A)");
  const source = isAge
    ? base
    : "https://developers.google.com/speed/public-dns/docs/doh/json";
  const code = isAge ? "registration" : "dns";
  try {
    const url = isAge
      ? base + "domain/" + d
      : catalog.dns +
        "?" +
        new URLSearchParams({
          name: d,
          type: "A",
          edns_client_subnet: "0.0.0.0/0",
        });
    const json = await limitedJSON(url, signal);
    if (isAge) {
      requireField(
        json.ldhName.toLowerCase().replace(/\.$/, "") === d &&
          Array.isArray(json.events),
      );
      const stamp = json.events.find(
        (e) => e.eventAction === "registration",
      )?.eventDate;
      requireField(
        /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(
          stamp,
        ),
      );
      const date = stamp.slice(0, 10);
      requireField(
        new Date(date + "T00:00:00Z").toISOString().slice(0, 10) === date,
      );
      const age = Math.floor((Date.now() - Date.parse(stamp)) / 86400000);
      requireField(Number.isFinite(age) && age >= 0);
      const rule = catalog.rules.registration;
      return finding(
        code,
        title,
        bi(d + " · " + age + " dias", d + " · " + age + " days"),
        rule.explanation,
        age < 30 ? rule.weight : 0,
        source,
        advice,
      );
    }
    requireField(
      json.Status === 0 &&
        !json.TC &&
        json.Question[0].name.toLowerCase().replace(/\.$/, "") === d &&
        json.Question[0].type === 1 &&
        Array.isArray(json.Answer),
    );
    const count = json.Answer.filter(
      (a) =>
        a.type === 1 &&
        typeof a.data === "string" &&
        /^\d{1,3}(?:\.\d{1,3}){3}$/.test(a.data) &&
        a.data.split(".").every((n) => +n <= 255),
    ).length;
    requireField(count > 0);
    return finding(
      code,
      title,
      d + " · A × " + count,
      bi(
        "A presença de DNS não comprova a identidade.",
        "A DNS record does not establish identity.",
      ),
      0,
      source,
    );
  } catch (err) {
    if (err.message === "429") cooldown = Date.now() + 60000;
    const reason =
      err.message === "429"
        ? bi("Limite do serviço (429)", "Service limit (429)")
        : signal.aborted
          ? bi("Tempo esgotado", "Timed out")
          : bi(
              "Sem dados verificáveis ou acesso bloqueado (CORS)",
              "No verifiable data or access blocked (CORS)",
            );
    return finding(code, title, reason, advice, 0, source, advice, "falhou");
  }
}
function offerLookup(data, out) {
  if (data.findings.some((f) => ["ip", "credentials", "port"].includes(f.id)))
    return;
  const age = node(
    "button",
    bi("Consultar idade do domínio", "Check domain age")[lang],
    "pick",
  );
  age.id = "age";
  const area = node("section");
  area.setAttribute("aria-live", "polite");
  area.append(age);
  out.append(area);
  age.onclick = () => {
    const d = registrationName(data.host);
    const suffix = d.split(".").at(-1);
    if (!Object.hasOwn(catalog.rdap, suffix)) {
      area.textContent = bi(
        "Não foi possível verificar este sufixo. Nada foi enviado.",
        "Unsupported suffix. Nothing was sent.",
      )[lang];
      return;
    }
    const base = catalog.rdap[suffix];
    const consent = node(
      "button",
      bi("Consultar agora", "Check now")[lang],
      "pick",
    );
    consent.id = "consent";
    area.replaceChildren(
      node(
        "p",
        bi(
          "Se continuar, " +
            new URL(base).hostname +
            " e dns.google receberão " +
            d +
            " e seu IP. O caminho e o texto não serão enviados.",
          "Continuing sends " +
            d +
            " and your IP to " +
            new URL(base).hostname +
            " and dns.google. No path or message is sent.",
        )[lang],
      ),
      consent,
    );
    consent.focus();
    consent.onclick = async () => {
      if (Date.now() < cooldown) {
        area.textContent = bi(
          "Aguarde antes de consultar novamente.",
          "Wait before checking again.",
        )[lang];
        return;
      }
      cooldown = Date.now() + 6000;
      area.textContent = bi("Consultando…", "Checking…")[lang];
      const controller = new AbortController(),
        timer = setTimeout(() => controller.abort(), 5500);
      const extra = await Promise.all(
        [true, false].map((flag) => metadata(d, base, flag, controller.signal)),
      );
      clearTimeout(timer);
      if (current !== data) return;
      const updated = localReport("url", [...data.findings, ...extra], advice);
      if (!updated.score) {
        updated.label = data.label;
        updated.action = data.official
          ? advice
          : bi(
              "A página não foi aberta. Confirme o pedido por outro canal.",
              "The page was not opened. Verify the request independently.",
            );
      }
      render({
        ...updated,
        host: data.host,
        domain: data.domain,
        official: data.official,
        scope: "metadata",
      });
    };
  };
}
