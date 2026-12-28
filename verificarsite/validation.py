"""Parsing is not authorization. Only checked() returns a connectable URL."""

import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import quote, urlsplit

import idna
from publicsuffixlist import PublicSuffixList

PSL = PublicSuffixList()
LOCAL = (
    "local",
    "internal",
    "localhost",
    "home.arpa",
    "onion",
    "nip.io",
    "sslip.io",
    "localtest.me",
    "lvh.me",
    "xip.io",
)
RESERVED = ("test", "invalid", "example", "example.com", "example.net", "example.org")
EXCLUDED = tuple(
    map(
        ipaddress.ip_network,
        (
            "168.63.129.16/32",
            "192.0.0.0/24",
            "192.88.99.0/24",
            "64:ff9b::/96",
            "64:ff9b:1::/48",
            "::ffff:0:0/96",
            "2002::/16",
            "2001::/23",
            "3fff::/20",
            "fec0::/10",
        ),
    )
)


def public_ip(value: str) -> str:
    ip = ipaddress.ip_address(value)
    if (
        "%" in value
        or not ip.is_global
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_unspecified
        or any(ip in net for net in EXCLUDED)
    ):
        raise ValueError("IP não público ou especial.")
    return str(ip)


def under(host: str, domains: tuple[str, ...]) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


@dataclass(frozen=True)
class Target:
    scheme: str
    host: str
    port: int
    authority: str
    path: str
    credentials: bool
    literal: bool

    @property
    def domain(self) -> str:
        return self.host if self.literal else PSL.privatesuffix(self.host) or self.host

    @property
    def origin(self) -> str:
        return self.scheme + "://" + self.authority

    @property
    def url(self) -> str:
        return self.origin + self.path

    @property
    def blocked(self) -> bool:
        return (
            self.credentials or self.port not in (80, 443) or under(self.host, RESERVED)
        )


def parse(raw: str) -> Target:
    if (
        not isinstance(raw, str)
        or len(raw) > 2048
        or any(ord(c) < 32 or ord(c) == 127 for c in raw)
    ):
        raise ValueError("Entrada inválida.")
    value = raw.strip(" ")
    if not value or "\\" in value or any(c.isspace() for c in value):
        raise ValueError("URL inválida.")
    if "://" not in value:
        # Distinguish a bare domain:port from an unsupported scheme in linear time.
        authority = re.split(r"[/#?]", value, maxsplit=1)[0]
        prefix, separator, suffix = authority.partition(":")
        if separator and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9+.-]*", prefix):
            if "." not in prefix or not suffix.isascii() or not suffix.isdecimal():
                raise ValueError("Use HTTP ou HTTPS.")
        value = "https://" + value
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("Use HTTP ou HTTPS.")
    netloc = parts.netloc.rsplit("@", 1)[-1]
    port = parts.port
    if port == 0 or netloc.endswith(":") or "%" in netloc:
        raise ValueError("Autoridade inválida.")
    name = parts.hostname.removesuffix(".")
    if "[" in netloc or "]" in netloc:
        if not re.fullmatch(r"\[[0-9A-Fa-f:.]+\](?::[0-9]+)?", netloc):
            raise ValueError("IPv6 inválido.")
        host = public_ip(name)
        authority = f"[{host}]"
        literal = True
    else:
        try:
            host = idna.encode(name, uts46=True, std3_rules=True).decode("ascii")
        except idna.IDNAError as exc:
            raise ValueError("Domínio inválido.") from exc
        if host.endswith(".") or under(host, LOCAL) or "." not in host:
            raise ValueError("Não aceitamos endereços internos ou incompletos.")
        literal = bool(re.fullmatch(r"(?:[0-9]+|0x[0-9a-f]*)", host.split(".")[-1]))
        if literal and (name != host or public_ip(host) != host):
            raise ValueError("IP ambíguo.")
        authority = host
    if port is not None:
        authority += f":{port}"
    path = quote(parts.path, safe="/%:@!$&'()*+,;=-._~")
    if parts.query:
        path += "?" + quote(parts.query, safe="/%?:@!$&'()*+,;=-._~")
    return Target(
        parts.scheme,
        host,
        port or (443 if parts.scheme == "https" else 80),
        authority,
        path,
        "@" in parts.netloc,
        literal,
    )


def checked(raw: str) -> Target:
    target = parse(raw)
    if target.blocked:
        raise ValueError("Conexão não permitida.")
    return target


def normalize_public_url(raw: str) -> str:
    target = parse(raw)
    if (
        target.credentials
        or target.port not in (80, 443)
        or under(target.host, ("test", "invalid", "example"))
    ):
        raise ValueError("URL não permitida.")
    return target.url
