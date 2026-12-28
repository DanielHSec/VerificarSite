"""Deterministic policy. Never subtract points for hygiene or missing data."""

from dataclasses import asdict, dataclass
from typing import Any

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
        bi(evidence, evidence) if isinstance(evidence, str) else evidence,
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


def report(
    target: Target,
    items: list[Finding],
    chain: list[dict[str, Any]],
    demo: bool = False,
) -> dict[str, Any]:
    missing = [f.id for f in items if f.state == "falhou"]
    score = sum(f.weight for f in items)
    result = (
        "high"
        if score >= 60
        else "attention"
        if score
        else "unknown"
        if missing
        else "clear"
    )
    label, action = VERDICTS[result]
    return {
        "schema_version": "1.0",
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
