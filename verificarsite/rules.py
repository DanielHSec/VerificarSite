"""Deterministic policy. Never subtract points for hygiene or missing data."""

import unicodedata
from dataclasses import asdict, dataclass, replace
from typing import Any

from .catalog import recognize
from .validation import Target

URL = "https://url.spec.whatwg.org/"
IDN = "https://www.unicode.org/reports/tr39/"
RDAP = "https://www.registro.br/rdap/"
DNS = "https://www.rfc-editor.org/rfc/rfc1035"
TLS = "https://www.rfc-editor.org/rfc/rfc9525"
HTTP = "https://www.rfc-editor.org/rfc/rfc9110"
HTML = "https://html.spec.whatwg.org/multipage/forms.html"
HEADERS = "https://owasp.org/www-project-secure-headers/"
BRAND = "https://publicsuffix.org/list/"
VT = "https://docs.virustotal.com/reference/domain-info"


def bi(pt: str, en: str) -> dict[str, str]:
    return {"pt": pt, "en": en}


@dataclass(frozen=True)
class Rule:
    category: str
    weight: int
    title: dict[str, str]
    explanation: dict[str, str]
    recommendation: dict[str, str]
    reference: str


OFFICIAL = bi(
    "Abra o aplicativo oficial ou digite o endereço que já conhece.",
    "Open the official app or type a known address.",
)
CHECK = bi(
    "Confirme a origem por outro canal antes de continuar.",
    "Verify the sender independently before continuing.",
)
STOP = bi(
    "Não envie dados nem faça pagamentos por este link.",
    "Do not submit information or pay through this link.",
)
TECH = bi(
    "Use como contexto técnico. Isso não comprova quem opera o site.",
    "Use as technical context. This does not establish who runs the site.",
)
RULES = {
    "credentials": Rule(
        "url",
        45,
        bi("Texto antes de @", "Text before @"),
        bi(
            "O destino vem depois de @. O prefixo pode disfarçá-lo.",
            "The destination follows @. A prefix can disguise it.",
        ),
        STOP,
        URL,
    ),
    "port": Rule(
        "url",
        15,
        bi("Porta incomum", "Unusual port"),
        bi(
            "Apenas 80 e 443 podem ser acessadas.",
            "Connections are limited to 80 and 443.",
        ),
        CHECK,
        URL,
    ),
    "idn": Rule(
        "url",
        0,
        bi("Nome internacionalizado", "Internationalized name"),
        bi(
            "A forma ASCII revela o punycode. Acentos também o utilizam.",
            "The ASCII form reveals punycode. Accented letters use it too.",
        ),
        CHECK,
        IDN,
    ),
    "registration": Rule(
        "registry",
        20,
        bi("Idade do domínio", "Domain age"),
        bi(
            "Menos de 30 dias sugere pouco histórico. Empresas novas também se enquadram.",
            "Under 30 days means little history. New businesses qualify too.",
        ),
        CHECK,
        RDAP,
    ),
    "tls": Rule(
        "hygiene",
        0,
        bi("Certificado e conexão TLS", "Certificate and TLS connection"),
        bi(
            "Quando disponível, veja protocolo, emissor, nomes e intervalo de validade em GMT.",
            "When available, see protocol, issuer, names and validity period in GMT.",
        ),
        TECH,
        TLS,
    ),
    "route": Rule(
        "http",
        0,
        bi("Resposta do destino", "Destination response"),
        bi(
            "Cada redirecionamento pode levar a outro operador.",
            "Each redirect may lead to another operator.",
        ),
        CHECK,
        HTTP,
    ),
    "hsts": Rule(
        "hygiene",
        0,
        bi("HSTS", "HSTS"),
        bi(
            "Uma política ativa pede ao navegador que prefira HTTPS.",
            "An active policy directs browsers to use HTTPS.",
        ),
        TECH,
        HEADERS,
    ),
    "refresh": Rule(
        "content",
        10,
        bi("Redirecionamento no HTML", "HTML redirect"),
        bi(
            "A página pode mudar de destino depois de abrir.",
            "The page may navigate after opening.",
        ),
        CHECK,
        HTML,
    ),
}
for kind in ("A", "AAAA"):
    RULES[kind] = Rule(
        "dns",
        0,
        bi(kind, kind),
        bi("Endereços publicados no DNS.", "Addresses published in DNS."),
        TECH,
        DNS,
    )

RULES.update(
    {
        "ip": Rule(
            "url",
            15,
            bi("IP no endereço", "IP address in URL"),
            bi(
                "Sem um nome, fica mais difícil conferir a organização.",
                "Without a name, verifying the organization is harder.",
            ),
            CHECK,
            URL,
        ),
        "short": Rule(
            "url",
            15,
            bi("Link encurtado", "Shortened link"),
            bi(
                "Um encurtador esconde o destino na mensagem.",
                "A shortener conceals the destination in the message.",
            ),
            CHECK,
            HTTP,
        ),
        "encoded": Rule(
            "url",
            10,
            bi("Codificação excessiva", "Excessive encoding"),
            bi(
                "Sequências repetidas podem dificultar a leitura do caminho.",
                "Repeated escapes can obscure the path.",
            ),
            CHECK,
            URL,
        ),
        "mixed": Rule(
            "url",
            25,
            bi("Alfabetos misturados", "Mixed scripts"),
            bi(
                "Letras de alfabetos diferentes podem ter a mesma aparência.",
                "Letters from different scripts can look alike.",
            ),
            OFFICIAL,
            IDN,
        ),
        "homograph": Rule(
            "url",
            65,
            bi("Letras parecidas com as de uma marca", "Lookalike brand characters"),
            bi(
                "O nome imita uma marca com caracteres visualmente semelhantes.",
                "Visually similar characters imitate a brand.",
            ),
            OFFICIAL,
            IDN,
        ),
        "typo": Rule(
            "url",
            40,
            bi("Grafia próxima à de uma marca", "Near match to a brand"),
            bi(
                "O nome difere de uma marca por uma edição ou troca de posição.",
                "The name is one edit or transposition away from a brand.",
            ),
            OFFICIAL,
            BRAND,
        ),
        "brand": Rule(
            "url",
            40,
            bi("Marca fora do domínio conhecido", "Brand outside its known domain"),
            bi(
                "Qualquer pessoa pode incluir uma marca no próprio endereço. A lista de domínios oficiais é limitada.",
                "Anyone can place a brand in an address. The official domain list is limited.",
            ),
            OFFICIAL,
            BRAND,
        ),
        "lure": Rule(
            "url",
            25,
            bi("Marca associada a uma solicitação", "Brand paired with a request"),
            bi(
                "O endereço usa uma marca não confirmada junto a um termo de pagamento, acesso ou entrega.",
                "An unverified brand appears with a payment, sign-in or delivery term.",
            ),
            STOP,
            BRAND,
        ),
        "changed": Rule(
            "http",
            10,
            bi("Mudança de domínio", "Domain change"),
            bi(
                "O domínio registrável mudou. Isso também ocorre em logins legítimos.",
                "The registrable domain changed. Legitimate sign-ins can do this too.",
            ),
            CHECK,
            HTTP,
        ),
        "downgrade": Rule(
            "http",
            25,
            bi("Queda para HTTP", "Downgrade to HTTP"),
            bi(
                "A conexão seguinte perdeu a proteção do HTTPS.",
                "The next connection lost HTTPS protection.",
            ),
            STOP,
            HTTP,
        ),
        "sensitive": Rule(
            "content",
            65,
            bi("Destino do formulário sensível", "Sensitive form destination"),
            bi(
                "Senha ou cartão pode ser enviado por HTTP ou para outro domínio. Provedores de pagamento também podem ser externos.",
                "Passwords or card data may travel over HTTP or to a different domain. Payment providers can also be external.",
            ),
            STOP,
            HTML,
        ),
        "hidden": Rule(
            "content",
            10,
            bi("Iframe oculto", "Hidden iframe"),
            bi(
                "Uma página invisível pode carregar conteúdo adicional, inclusive serviços legítimos.",
                "An invisible frame may load additional content, including legitimate services.",
            ),
            CHECK,
            HTML,
        ),
        "title": Rule(
            "content",
            20,
            bi("Marca no título", "Brand in page title"),
            bi(
                "O título cita uma marca fora da lista de endereços reconhecidos. Pode ser uma notícia.",
                "The title mentions a brand outside its recognized addresses. It could be a news story.",
            ),
            OFFICIAL,
            BRAND,
        ),
        "security": Rule(
            "hygiene",
            0,
            bi("Contato de segurança", "Security contact"),
            bi(
                "O arquivo security.txt pode indicar onde comunicar falhas.",
                "A security.txt file can indicate where to report issues.",
            ),
            TECH,
            "https://www.rfc-editor.org/rfc/rfc9116",
        ),
        "reputation": Rule(
            "reputation",
            45,
            bi("Reputação no VirusTotal", "VirusTotal reputation"),
            bi(
                "As detecções vêm de terceiros. A ausência delas não garante legitimidade.",
                "Third-party detections are not conclusive. Their absence does not establish legitimacy.",
            ),
            CHECK,
            VT,
        ),
    }
)
for key, header, pt, en in [
    (
        "csp",
        "Content-Security-Policy",
        "Restringe recursos da página.",
        "Restricts page resources.",
    ),
    (
        "framing",
        "Framing",
        "Pode limitar a inclusão em outras páginas.",
        "Can limit embedding on other pages.",
    ),
    (
        "nosniff",
        "X-Content-Type-Options",
        "nosniff restringe a interpretação de tipos.",
        "nosniff restricts content type guessing.",
    ),
    (
        "referrer",
        "Referrer-Policy",
        "Controla o envio da origem ao navegar.",
        "Controls referrer information when navigating.",
    ),
    (
        "cookies",
        "Cookies",
        "Contagem de atributos, sem nomes ou valores.",
        "Counts of attributes without names or values.",
    ),
]:
    RULES[key] = Rule("hygiene", 0, bi(header, header), bi(pt, en), TECH, HEADERS)
for key, pt, en, rfc in [
    ("NS", "Servidores de nomes.", "Name servers.", 1035),
    ("MX", "Servidores de e-mail.", "Mail exchangers.", 1035),
    (
        "CAA",
        "Autoridades certificadoras indicadas.",
        "Listed certificate authorities.",
        8659,
    ),
    ("SPF", "Política de envio de e-mail.", "Mail sender policy.", 7208),
    (
        "DMARC",
        "Política de autenticação de mensagens.",
        "Message authentication policy.",
        7489,
    ),
    (
        "DNSSEC",
        "Registro DS observado. Não valida a cadeia.",
        "Observed DS record. Does not validate the chain.",
        4034,
    ),
]:
    RULES[key] = Rule(
        "dns",
        0,
        bi(key, key),
        bi(pt, en),
        TECH,
        f"https://www.rfc-editor.org/rfc/rfc{rfc}",
    )
ERRORS = {
    "blocked": bi(
        "A política de rede impediu o acesso.", "Network policy blocked access."
    ),
    "dns": bi("O DNS não respondeu por completo.", "DNS resolution was incomplete."),
    "timeout": bi("O prazo da consulta terminou.", "The request timed out."),
    "response": bi(
        "Resposta indisponível ou inválida.", "Response unavailable or invalid."
    ),
    "size": bi("Resposta acima do limite.", "Response exceeded the size limit."),
    "encoding": bi(
        "Compressão não suportada ou incompleta.",
        "Unsupported or incomplete compression.",
    ),
    "redirect": bi(
        "Redirecionamento inválido ou limite atingido.",
        "Invalid redirect or redirect limit reached.",
    ),
    "tls": bi("Falha ao negociar TLS.", "TLS negotiation failed."),
    "certificate": bi(
        "Certificado recusado. Código de validação",
        "Certificate rejected. Verification code",
    ),
    "http": bi(
        "A página não retornou conteúdo HTML utilizável.",
        "Page returned no usable HTML.",
    ),
    "registry": bi(
        "Registro ou data de criação indisponível.",
        "Registry or creation date unavailable.",
    ),
    "quota": bi("Limite de consultas atingido.", "Request limit reached."),
}


@dataclass(frozen=True)
class Finding:
    id: str
    category: str
    state: str
    severity: str
    weight: int
    title: dict[str, str]
    evidence: dict[str, str]
    explanation: dict[str, str]
    recommendation: dict[str, str]
    reference: str


def finding(
    code: str, evidence: str | dict[str, str], state: str = "informativo"
) -> Finding:
    # External DNS, TLS and HTTP strings also reach terminals and exported files.
    values = bi(evidence, evidence) if isinstance(evidence, str) else evidence
    safe = {
        lang: "".join(
            char if unicodedata.category(char) not in ("Cc", "Cf", "Cs") else " "
            for char in text
        )
        for lang, text in values.items()
    }
    r = RULES[code]
    weight = r.weight if state == "sinal" else 0
    severity = (
        "high"
        if weight >= 50
        else "medium"
        if weight >= 20
        else "low"
        if weight
        else "info"
    )
    return Finding(
        code,
        r.category,
        state,
        severity,
        weight,
        r.title,
        safe,
        r.explanation,
        r.recommendation,
        r.reference,
    )


def failed(code: str, reason: str, detail: str = "") -> Finding:
    msg = ERRORS.get(reason, ERRORS["response"])
    return finding(
        code, {k: (v + " " + detail).strip() for k, v in msg.items()}, "falhou"
    )


VERDICTS = {
    "high": (bi("Risco alto", "High risk"), STOP),
    "attention": (bi("Atenção", "Caution"), OFFICIAL),
    "clear": (
        bi("Nenhum sinal relevante encontrado", "No relevant signs found"),
        CHECK,
    ),
    "unknown": (
        bi("Inconclusivo", "Inconclusive"),
        bi(
            "Faltam evidências. Não use este link para enviar dados.",
            "Evidence is incomplete. Do not use this link to submit data.",
        ),
    ),
}


# Technical observations cannot create a scam warning on their own.
CONTEXT = {"hidden", "refresh", "changed", "encoded", "title"}
IDENTITY = {"typo", "homograph", "mixed", "brand"}
ESSENTIAL = {"A", "AAAA", "tls", "route", "registration", "sensitive"}
RULES["registration_date"] = replace(RULES["registration"], weight=0)
RULES["theme"] = Rule(
    "url",
    40,
    bi("Tema de serviço público ou cobrança", "Public service or fee wording"),
    bi(
        "O nome usa termos de benefícios, governo, taxas ou entregas fora de gov.br. Um serviço particular pode usar os mesmos termos.",
        "The name mentions public services, benefits, fees or deliveries outside gov.br. Private services can use the same terms.",
    ),
    OFFICIAL,
    BRAND,
)
RULES["similar"] = Rule(
    "dns",
    0,
    bi("Domínio semelhante", "Similar domain"),
    bi(
        "Somente a presença de servidores de nomes é observada.",
        "Only the presence of name servers is checked.",
    ),
    CHECK,
    DNS,
)
RULES["abuse"] = Rule(
    "registry",
    0,
    bi("Contato de abuso RDAP", "RDAP abuse contact"),
    bi(
        "Endereço declarado para denúncias. Confirme no registro antes de enviar.",
        "Reported abuse mailbox. Confirm with the registry before sending.",
    ),
    CHECK,
    "https://www.rfc-editor.org/rfc/rfc9083.html",
)
RULES["certificate"] = Rule(
    "http",
    25,
    bi("Certificado recusado", "Certificate rejected"),
    bi(
        "O TLS não confirmou a identidade do destino. Confira o relógio e a rede antes de atribuir a causa ao site.",
        "TLS could not establish the destination identity. Check local time and network before blaming the site.",
    ),
    STOP,
    TLS,
)
RULES["body"] = Rule(
    "http",
    0,
    bi("Leitura parcial", "Partial read"),
    bi(
        "O trecho recebido pode omitir formulários ou outros sinais.",
        "The captured prefix may omit forms or other signals.",
    ),
    CHECK,
    HTTP,
)
ERRORS["robots"] = bi(
    "O site bloqueou a leitura automática.", "The site blocked automated reading."
)


def calibrate(items: list[Finding]) -> list[Finding]:
    anchors = {
        f.id for f in items if f.weight >= 25 and f.id not in CONTEXT | {"certificate"}
    }
    identity = max((f.weight for f in items if f.id in IDENTITY), default=0)
    seen = set()
    out = []
    for f in items:
        if not f.weight:
            out.append(f)
            continue
        group = "identity" if f.id in IDENTITY else f.id
        suppressed = (
            group in seen
            or (f.id in IDENTITY and f.weight < identity)
            or (f.id in CONTEXT and not anchors)
            or (f.id == "title" and identity > 0)
        )
        if suppressed:
            out.append(replace(f, weight=0, severity="info", state="informativo"))
        else:
            seen.add(group)
            out.append(f)
    return out


def report(
    target: Target,
    items: list[Finding],
    chain: list[dict[str, Any]],
    demo: bool = False,
) -> dict[str, Any]:
    items = calibrate(items)
    missing = [f.id for f in items if f.state == "falhou"]
    score = sum(f.weight for f in items)
    result = (
        "high"
        if score >= 60
        else "attention"
        if score
        else "unknown"
        if ESSENTIAL.intersection(missing)
        else "clear"
    )
    label, action = VERDICTS[result]
    official = recognize(target, chain)
    if official and not score:
        label = bi(
            "Endereço oficial reconhecido · " + official["brand"],
            "Official address recognized · " + official["brand"],
        )
        action = bi(
            "O domínio consta no catálogo. Confira o pedido no aplicativo antes de agir.",
            "The domain is listed. Verify the request in the app before acting.",
        )
    return {
        "schema_version": "2.0",
        "scope": "demo" if demo else "network",
        "official": official,
        "demo": demo,
        "host": target.host,
        "domain": target.domain,
        "verdict": result,
        "label": label,
        "action": action,
        "score": score,
        "coverage": {
            "completed": len(items) - len(missing),
            "total": len(items),
            "failed": missing,
        },
        "chain": chain,
        "findings": [asdict(f) for f in items],
    }
