"use strict";
// Text only. No resolver, browser navigation, target requests or DNS hints.
const suffixes = new Set(catalog.suffixes);
function registrable(host, list = suffixes) {
  const labels = host.split(".");
  for (let i = 0; i < labels.length; i++) {
    const tail = labels.slice(i).join(".");
    if (list.has("!" + tail)) return tail;
    if (list.has(tail) || list.has("*." + labels.slice(i + 1).join(".")))
      return labels.slice(Math.max(0, i - 1)).join(".");
  }
  return labels.slice(-2).join(".");
}
function compact(s) {
  return s
    .normalize("NFKD")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
}
function shape(word) {
  return compact(Array.from(word, (c) => catalog.shapes[c] || c).join(""))
    .replaceAll("rn", "m")
    .replaceAll("vv", "w")
    .replace(/[l1]/g, "i");
}
function near(a, b) {
  if (a.length > b.length) return near(b, a);
  if (b.length - a.length > 1 || a === b) return false;
  for (let i = 0; i < a.length; i++) {
    if (a[i] === b[i]) continue;
    if (a.length < b.length) return a.slice(i) === b.slice(i + 1);
    return (
      a.slice(i + 1) === b.slice(i + 1) ||
      (a[i] === b[i + 1] &&
        a[i + 1] === b[i] &&
        a.slice(i + 2) === b.slice(i + 2))
    );
  }
  return true;
}
const aliases = Object.entries(catalog.aliases).map(([alias, key]) => [
  alias,
  key,
  shape(alias),
]);
const words = (s) => s.toLowerCase().match(/[\p{Letter}\p{Number}]+/gu) || [];
const vocabulary = new Set([
  ...catalog.lures,
  ...catalog.themes,
  ...catalog.connectors,
]);
function splitKnown(word) {
  const parts = new Map([[word.length, []]]);
  for (let i = word.length - 1; i >= 0; i--) {
    for (let j = word.length; j > i; j--) {
      if (parts.has(j) && vocabulary.has(word.slice(i, j))) {
        parts.set(i, [word.slice(i, j), ...parts.get(j)]);
        break;
      }
    }
  }
  return parts.get(0);
}
function identity(name, owns, place) {
  const tokens = words(name),
    opts = new Set(tokens);
  for (let i = 0; i < tokens.length; i++)
    for (let n = 2; n <= 4; n++) {
      const combo = tokens.slice(i, i + n).join("");
      if (
        Object.hasOwn(catalog.aliases, combo) ||
        catalog.themes.includes(combo)
      )
        opts.add(combo);
    }
  const terms = new Set([...opts].flatMap((w) => splitKnown(compact(w)) || []));
  const gov = owns(catalog.governmentSuffixes);
  if (gov) {
    terms.delete("gov");
    terms.delete("govbr");
  }
  const agency = owns(["gov.br"]);
  let best;
  const lures = [...terms].filter((w) => catalog.lures.includes(w));
  for (const word of opts) {
    const norm = compact(word),
      look = shape(word);
    for (const [alias, key, form] of aliases) {
      if (owns(catalog.brands[key]) || (agency && catalog.agencies.includes(key))) continue;
      const hidden = form === look && alias !== word,
        common = catalog.common.includes(alias) || alias.length < 4;
      let rank,
        context = [...lures];
      if (hidden) rank = 3;
      else if (word === alias) rank = 2;
      else if (
        !common &&
        alias.length >= 5 &&
        norm.length === alias.length + 1 &&
        near(alias, norm)
      ) rank = 1;
      else if (norm.includes(alias)) {
        const at = norm.indexOf(alias),
          before = splitKnown(norm.slice(0, at)),
          after = splitKnown(norm.slice(at + alias.length));
        if (!before || !after) continue;
        context.push(...before, ...after);
        rank = 2;
      } else if (
        !common &&
        alias.length >= 5 &&
        norm.length >= 4 &&
        (!name.includes("-") || lures.length) &&
        near(alias, norm)
      )
        rank = 1;
      else continue;
      const lure =
        context
          .filter((w) => catalog.lures.includes(w) &&
            (!common || !catalog.genericCommerce.includes(w)))
          .sort()[0] || "";
      if (word === alias && alias === place && !lure) continue;
      if (common && !lure && !(hidden && alias.length >= 4)) continue;
      if (
        !best ||
        rank > best.rank ||
        (rank === best.rank &&
          (key > best.key || (key === best.key && lure > best.lure)))
      )
        best = { rank, key, lure };
    }
  }
  const any = (list) => list.some((w) => terms.has(w));
  if (
    !best &&
    !gov &&
    !Object.values(catalog.brands).some(owns) &&
    (any(catalog.themes) ||
      (any([
        "encomenda",
        "entrega",
        "pacote",
        "pedido",
        "encomendas",
        "pacotes",
      ]) &&
        any([
          "taxada",
          "taxado",
          "taxadas",
          "taxados",
          "retida",
          "retido",
          "taxa",
          "taxas",
          "tributacao",
          "alfandega",
          "liberacao",
          "importacao",
        ])))
  )
    return { theme: true };
  return best;
}
function lexical(raw) {
  requireField(raw.length <= 2048 && !/[\s\\]/.test(raw));
  const text = raw.includes("://") ? raw : "https://" + raw;
  const u = new URL(text);
  const host = u.hostname.replace(/\.$/, "");
  const orig = text.split("://")[1].split(/[/?#]/, 1)[0];
  const owns = (domains) =>
    domains.some((d) => host === d || host.endsWith("." + d));
  const ip = host.startsWith("[") || /^[\d.]+$/.test(host);
  requireField(
    ["https:", "http:"].includes(u.protocol) &&
      host.length <= 253 &&
      !owns(catalog.local) &&
      (host.includes(".") || ip) &&
      !orig.endsWith(":"),
  );
  if (ip && !host.startsWith("["))
    requireField(orig.split("@").pop().split(":")[0] === host);
  if (!ip)
    requireField(
      host
        .split(".")
        .every(
          (d) =>
            /^[a-z0-9-]{1,63}$/.test(d) &&
            !d.startsWith("-") &&
            !d.endsWith("-"),
        ),
    );
  const name = decodeHost(host),
    items = [];
  function add(id, ev, state = "sinal") {
    const rule = catalog.rules[id];
    items.push(
      finding(
        id,
        rule.title,
        ev,
        rule.explanation,
        state === "sinal" ? rule.weight : 0,
        rule.reference,
        rule.recommendation,
        state,
      ),
    );
  }
  if (orig.includes("@")) add("credentials", "…@" + host);
  if (u.port && !["80", "443"].includes(u.port)) add("port", u.port);
  if (ip) add("ip", host);
  if (owns(catalog.short)) add("short", host);
  add("idn", host, name === host ? "ok" : "informativo");
  const path = u.pathname + u.search;
  const mixed = name
    .split(".")
    .some(
      (label) =>
        [
          /\p{Script=Latin}/u,
          /\p{Script=Cyrillic}/u,
          /\p{Script=Greek}/u,
        ].filter((re) => re.test(label)).length > 1,
    );
  const suffix = Object.keys(catalog.official)
    .filter((d) => owns([d]))
    .sort((a, b) => b.length - a.length)[0];
  // The service label belongs to the platform, not the tenant.
  const boundary = [suffix, ...catalog.shared.filter((d) => owns([d]))]
    .filter(Boolean)
    .sort((a, b) => b.length - a.length)[0];
  const candidate = boundary
    ? name.split(".").slice(0, -boundary.split(".").length).join(".")
    : name;
  // Match only an unmodified geographic name at the root, never a tenant.
  const root = host.replace(/^www\./, "").match(/^([a-z]+)\.[a-z]{2}$/)?.[1];
  const place = !boundary && catalog.placeNames.includes(root) ? root : null;
  const match = !ip && identity(candidate, owns, place);
  if (mixed)
    add("mixed", host, match && !match.theme ? "informativo" : "sinal");
  if (match?.theme) add("theme", host);
  else if (match) {
    add(
      ["", "typo", "brand", "homograph"][match.rank],
      host + " ≠ " + catalog.brands[match.key][0],
    );
    if (match.lure) add("lure", match.key + " + " + match.lure);
  } else if (!ip) add("brand", host, "ok");
  const escapes = (path.match(/%[0-9a-f]{2}/gi) || []).length;
  if (escapes >= 8 || /%25[\da-f]{2}/i.test(path))
    add(
      "encoded",
      String(escapes),
      items.some((f) => f.weight >= 25) ? "sinal" : "informativo",
    );
  const result = localReport(
    "url",
    items,
    bi(
      "Só o texto foi examinado. Evite inserir dados. Para consultar o site, use a instalação local.",
      "Only the text was checked. Avoid submitting data. Install locally to inspect the site.",
    ),
  );
  if (
    !owns(catalog.shared) &&
    !items.some((f) => ["credentials", "port"].includes(f.id))
  ) {
    const site = suffix;
    if (site) {
      result.official = catalog.official[site];
      const brand = result.official.brand;
      if (!result.score) {
        result.label = bi(
          "Endereço oficial reconhecido · " + brand,
          "Official address recognized · " + brand,
        );
        result.action = bi(
          "Só conferimos o domínio no catálogo. O link pode redirecionar. Confirme o pedido pelo aplicativo.",
          "Only the domain matched the catalogue. The link may redirect. Confirm the request in the app.",
        );
      }
    }
  }
  if (result.score)
    result.action = items.find((f) => f.weight)?.recommendation || advice;
  result.host = host;
  result.domain = ip ? host : registrable(host);
  return result;
}
readers.set("url", lexical);
