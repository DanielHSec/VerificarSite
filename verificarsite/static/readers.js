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
// Match situations, never assign points for a currency, a deadline or a brand by itself.
function situations(raw, hasLink, hasPhone) {
  const text = raw
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/https?:\/\/\S+/g, " ")
    .replace(/\s+/g, " ");
  const has = (re) => re.test(text);
  // Conditional threats such as "caso não pague" are not safety advice.
  const adviceText = text.replace(/\b(caso|se|quando) (?:vc |voce |o cliente )?nao /g, " ");
  const preventive =
    /\b(nunca|jamais|(?:sao |e )?(?:sinais?|indicios?) de (?:golpe|fraude)|nao (?:ha (?:lucro|retorno|rendimento) garantido|garante|pedimos|pede|solicitamos|solicita|informe|envie|compartilhe|passe|pague|faca|ligue|clique|instale|forneca)|cuidado com|desconfie|alerta de golpe|never (?:share|ask|send)|do not share)\b/.test(adviceText);
  const request = has(
    /\b(cliqu|acesse|acessar|confirme|confirmar|toque|abr[ai]|valid[ae]|verifiqu|verif[iy]|atuali[zs]|regulariz|quite|quitar|paguem?\b|pagamento|pix|boleto|deposite|transfer|transfir|manda|mande|envie|informe|passe|digite|preciso|precisando|ajud|chama|chame|ligue|retorne|disque|responda|preencha|cadast|solicit|resgat|saque|liber|instal|baix[ea]|link|pay|call|open|click|reply|send)/,
  );
  const money = has(
    /r\s*\$|\b(pix|conta|paga|pagu|boleto|transfer|transfir|dinheir|emprest|grana|reais|deposit|ajud|favor|quebra um galho|socorr|urgente|money|lend|bill|pay|help)/,
  );
  const relative = has(
    /\b(mano|mana|irmao|irma|vovo|net[ao]|sobrinh[ao]|mae|maezinha|maezoca|mamae|mainha|ma[e]+|pai|papai|painho|paiz[aã]o|filh[ao]|filhinh[ao]|tia|tio|vo|irma[oa]?|prima?|primo|amor|mom|mum|dad|son|daughter)\b/,
  );
  const changed =
    has(
      /\b(troq|mud[ae]|mudei|novo|nova|nov[ao] numero|outro|outra|perdi|perdeu|roub|furt|quebr|estrag|queim|danific|pifou|molh|caiu|salv|adicion|clon|sem acesso|sem celular|emprestad|new number|lost my|broke my)/,
    ) &&
    has(
      /\b(este|esse|essa|aqui|num|nro|nr|tel|cel|chip|zap|whats|wpp|contato|aparelho|fone|phone|number)/,
    );
  const call =
    hasPhone ||
    has(
      /\b(ligu|liga|disqu|telefon|retorn|entre em contato|central|chame|fale com|contate|contato|atendimento|whats|call)/,
    );
  const event = has(
    /\b(compr|transa|transfer|debito|tentativa|movimenta|saque|cartao|pix|operacao|acesso|invasao|invadid|purchase|charge)/,
  );
  const denial = has(
    /\b(nao (?:foi|reconhe|autoriz|realiz|fez|efetu|confirma|e voce|e vc)|desconhec|indevid|clonad|clonagem|contest|suspeit|fraude|invasao|invadid|cancel|estorn|bloquei|negue|not you|didn.t)/,
  );
  // Attach the adjective to the transaction, not to an unrelated sentence.
  const unusual = has(
    /\b(?:(?:transac(?:ao|oes)|movimentac(?:ao|oes)|operac(?:ao|oes)|compras?|debitos?|saques?|pagamentos?|transferencias?|pix) (?:estranh[ao]s?|atipic[ao]s?|incomu(?:m|ns)|inusitad[ao]s?)|unusual (?:activity|transactions?|payments?|charges?))\b/,
  );
  const delivery = has(
    /\b(correio|encom|entreg|pacot|objet|rastrei|remessa|mercadoria|alfandeg|postal|pedido|transportadora|shipping|delivery|parcel|package)/,
  );
  const fee = has(
    /\b(tax|tribut|impost|pendenc|pendente|retid|apreendid|alfande|aduanei|liber|cobranc|pagu|pix|desembara|regulariz|reentrega|frete|pagamento|multa|tarifa|fee|customs|postage)/,
  );
  const work = has(
    /\b(vag[ao]|emprego|contrat|selec|trabalh|renda extra|home.?office|remot|tarefa|miss[oõ]|job|work from home|hiring|freela)/,
  );
  const task = has(
    /\b(curt|lik[e]|avali|video|coment|seguind|inscrev|tarefa|cliques|postagens|pesquisas|compartilhando|testar produto|assistindo|reviews?)/,
  );
  // A first-person past tense alone does not promise a payout.
  const easy = has(
    /\b(ganh(?:e|a|o|os|ar|ando|ara|ariam|aria)\b|gan[ea]\b|receba|dinheiro facil|comissa|renda|por dia|ao dia|diari|por hora|reais|remuner|pagamos|pagamento|salario|deposit|taxa|antecipad|sem experiencia|whats|telegram|earn|daily|paid)|r\s*\$/,
  );
  const prize = has(
    /\b(ganhou|ganhaste|venceu|vencedor|sortead|premiad|contemplad|premi[oa]|brinde|sorteio|vale.?compr|cupom|presente|parabens|cashback|winner|prize|won a)/,
  );
  const lock = has(
    /\b(bloqu|suspens|suspend|suspen[ds]|cancel|restri[ct]|desativ|encerr|inativ|expir|perder|limitad|banid|irregular|locked|suspended|blocked)/,
  );
  const account = has(
    /\b(conta|cadastro|cartao|banco|acesso|cpf|chave|pix|perfil|senha|whats|email|instagram|netflix|assinatura|account|card|bank)/,
  );
  const traffic = has(
    /\b(cnh|multa|detran|habilitacao|carteira de motorista|ipva|infracao|infracoes|pontuacao|licenciamento)/,
  );
  const invest = has(
    /\b(invest|invist|aplic[ea]|aplicacao|rentabil|rendiment|renda|rende|lucro|retorno|cripto|bitcoin|trader|capital|robo|dobr|dinheiro|multiplic|pix|deposite|profit|return|crypto)/,
  );
  const promise = has(
    /\b(garant|(?:retorno|lucro|ganho) certo|sem (?:chance|risco) de perda|sem risco|risco zero|sem perder|certeiro|dobr|tripli|multiplic|na hora|guaranteed|risk.free)|%\s*(?:ao dia|por dia|diario|garant|ao mes|em \d)/,
  );
  const support = has(
    /\b(suporte|tecnic|atend|banco|equipe|seguranca|central|funcionario|analista|dispositivo|invasao|invadid|virus|fraude|whats|operador|support|helpdesk|security)/,
  );
  const secrets = has(
    /\b(cod(?:igo)?|token|sms|senha|cvv|pin|acesso remoto|acessar remot|any.?desk|team.?viewer|rustdesk|app|aplicativo|programa|tela|password|passcode|verification code|remote access)/,
  );
  const give = has(
    /\b(informe|envi[ae]|mand[ae]|pass[ea]|digit[ae]|fornec|diga|fale|compartilh[ae]\b|(?:pode|poderia|deve|precisa|favor|solicito|tem que) (?:me )?compartilhar\b|encaminh|precisamos|preciso (?:d[ao] )?(?:seu|sua|teu|tua) (?:token|senha|codigo|pin|cvv)\b|solicita|confirme|confirmar|repass|instal|baix[ea]|autoriz|permit|libere|send|provide|download|install|share)/,
  );
  // An infinitive can be part of a deadline or a past-tense account.
  const paymentDue =
    /\b(?:para (?:voce |vc )?pagar|pagar (?:a |o |uma? )?(?:taxa|tarifa|imposto|multa)|pagamento obrigatorio|(?:deve|precisa|tem que) pagar|pagar ate)\b/.test(
      text.replace(/\bconsegui pagar\b/g, " "),
    );
  const go = request || paymentDue || hasLink || hasPhone;
  const transferDemand = has(
    /\b(paga|pagu|emprest|pix|transf|manda|mande|deposi|dinheiro|ajud|send|pay|lend|help)/,
  );
  const noCall = has(
    /\b(sem ligar|nao (?:me )?lig|nao (?:posso|consigo) (?:falar|atender)|nao da pra (?:falar|atender)|dont call|do not call)/,
  );
  const renewedRequest = paymentDue || hasLink || hasPhone || has(
    /\b(?:pague|deposite|antecipe|transfira|acesse|clique|regularize|envie|mande|pagar (?:agora|novamente)|pay upfront)\b/,
  );
  const advance = has(
    /\b(pague|pagar|deposite|antecipe|transfira|envie (?:um )?pix|pay upfront)/,
  );
  const settled = !renewedRequest && has(
    /\b(?:paguei|pagamos|quitei|quitamos|consegui pagar|pagamento (?:d[ao] (?:multa|taxa|boleto) )?(?:foi )?(?:confirmado|recebido|aprovado|efetuado)|(?:ja (?:foi )?|foi )(?:pag[ao]|quitad[ao])|taxa (?:paga|quitada)|pago com sucesso)\b/,
  );
  const out = [];
  function add(ok, id, pt, en, why, english, act, action, weight = 45) {
    if (ok)
      out.push(
        finding(
          id,
          bi(pt, en),
          bi(why, english),
          bi(why, english),
          weight,
          anti,
          bi(act, action),
        ),
      );
  }
  if (
    !preventive ||
    hasLink ||
    hasPhone ||
    ((give || advance) && has(/\b(mas|porem|exceto|somente|agora|aqui)\b/))
  ) {
    add(
      money && !settled && (
        (changed && (relative || has(/\b(urgente|pix|transfer|emprest)/))) ||
        (relative && noCall && transferDemand)
      ),
      "relative",
      "Possível falso parente",
      "Possible family impersonation",
      "Alguém pede ajuda ou dinheiro usando outro contato ou evitando uma ligação.",
      "Someone asks for help or money from a different number or avoids a call.",
      "Ligue para o número antigo antes de ajudar.",
      "Call their previous number first.",
      65,
    );
    add(
      ((event && denial) || unusual) && call,
      "center",
      "Possível falsa central",
      "Possible fake call center",
      "O aviso de transação direciona a contestação a outro contato.",
      "A transaction alert directs disputes to a contact in the message.",
      "Confira o extrato e use o telefone impresso no cartão.",
      "Check the statement and call the number on your card.",
      65,
    );
    add(
      delivery && fee && go && !settled,
      "parcel",
      "Cobrança para liberar encomenda",
      "Parcel release fee",
      "A mensagem usa uma entrega para pedir uma taxa ou regularização.",
      "A delivery is used to demand a fee or clearance.",
      "Confira o rastreio no aplicativo da transportadora. Não pague pelo link.",
      "Use the carrier’s app to track the parcel. Do not pay via the link.",
      65,
    );
    add(
      (work && advance) || (work || task) &&
        easy &&
        (task ||
          has(
            /\b(telegram|whats|taxa|antecipad|pague|deposite|por dia|diaria|sem experiencia|daily)/,
          ) ||
          hasLink),
      "jobs",
      "Possível falsa vaga",
      "Possible job scam",
      "Uma oferta promete pagamento fácil ou cobra para começar.",
      "A job promises easy pay or requires an advance fee.",
      "Confirme a vaga com a empresa. Não antecipe dinheiro.",
      "Verify the vacancy with the company. Never pay upfront.",
    );
    add(
      prize &&
        go &&
        has(
          /\b(resgat|tax|pix|cliqu|pagu|liber|cadastr|cpf|receb|saque|claim|retir|acesse|confirme|frete|envie|link)|https?:/,
        ),
      "prize",
      "Prêmio condicionado",
      "Conditional prize",
      "O suposto prêmio exige uma ação, dados ou pagamento.",
      "A supposed prize asks for action, data or payment.",
      "Confira o regulamento diretamente com o organizador.",
      "Contact the organizer independently.",
    );
    add(
      lock && account && go && !settled,
      "lock",
      "Ameaça de bloqueio",
      "Account lock threat",
      "A ameaça de perder acesso pressiona você a agir.",
      "A threat of losing access pressures you to act.",
      "Abra o app pelo ícone e confira os avisos da conta.",
      "Open the app independently and check alerts.",
      65,
    );
    add(
      traffic &&
        !settled &&
        (go || lock) &&
        has(
          /\b(regular|susp|pagu|pix|desc|infr|pont|ultim|venc|quit|multa|bloq|cance|urg|pend|evit)/,
        ),
      "traffic",
      "Multa ou habilitação",
      "Traffic or licence demand",
      "Uma suposta pendência de trânsito pede providência imediata.",
      "A traffic violation is used to prompt immediate action.",
      "Consulte o Detran do seu estado pelo endereço oficial.",
      "Check directly with your transport authority.",
    );
    add(
      invest &&
        promise &&
        has(
          /\b(invest|invist|retorno|renda|rende|rendiment|dinheiro|lucro|ganh|dobr|tripli|pix|aplique|deposit|cripto|capital|profit|return)|%|r\s*\$/,
        ),
      "returns",
      "Retorno garantido",
      "Guaranteed return",
      "Uma oferta financeira promete ganho certo ou multiplicação rápida.",
      "A financial offer promises guaranteed or rapid returns.",
      "Não transfira dinheiro. Verifique a instituição no Banco Central ou na CVM.",
      "Do not transfer funds. Verify the institution with the regulator.",
      65,
    );
    add(
      secrets &&
        give &&
        (support ||
          has(
            /\b(codigo|token|senha|pin|anydesk|remoto|tela|password|verification code)/,
          )),
      "support",
      "Possível falso suporte",
      "Possible support impersonation",
      "O contato pede credenciais, código ou acesso ao aparelho.",
      "The contact requests credentials, a code or access to the device.",
      "Não compartilhe códigos nem instale aplicativos por orientação do contato.",
      "Do not share codes or install software at the sender’s request.",
      65,
    );
  }
  return out;
}
function message(raw) {
  requireField(raw.trim() && raw.length <= 32000);
  const urls = new Set();
  for (const token of raw.split(/[\s<>"'“”]+/)) {
    let s = token.replace(/^[([{]+/, "").replace(/[.,!?:;)\]}…]+$/, "");
    if (!/^(?:https?:\/\/|[\p{L}\d-]+\.[\p{L}\d-]+)/iu.test(s)) continue;
    if (s.length > 2048) throw Error();
    try {
      const scheme = /^https?:\/\//i.test(s);
      const u = new URL(scheme ? s : "https://" + s);
      if (
        u.hostname.includes(".") &&
        (scheme || /\.[a-z][a-z0-9-]+\.?$/i.test(u.hostname))
      )
        urls.add(s);
    } catch {
      continue;
    }
    if (urls.size > 80) throw Error();
  }
  const contacts = [
    ...new Set(
      raw
        .replace(/https?:\/\/\S+/gi, " ")
        .match(
          /(?<!\d)(?:0(?:800|300)(?:[ .-]?\d{3}[ .-]?\d{4})?|(?:\+?55\s*)?(?:\(?[1-9]\d\)?[ .-]?)?(?:9\d{4}|[2-5]\d{3})[ .-]?\d{4})(?!\d)/g,
        ) || [],
    ),
  ].slice(0, 20);
  const out = situations(raw, urls.size > 0, contacts.length > 0);
  if (contacts.length)
    out.push(
      finding(
        "phone",
        bi("Contato não verificado", "Unverified contact"),
        contacts.join(" · "),
        advice,
      ),
    );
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
  const report = localReport(
    "message",
    out,
    out.find((f) => f.weight)?.recommendation || advice,
    Array.from(urls).slice(0, 10),
  );
  report.contacts = contacts;
  return report;
}
readers.set("message", message);
