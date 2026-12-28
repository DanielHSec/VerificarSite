"""One egress boundary. No browser, proxy discovery, cookie jar or automatic redirects."""

import asyncio
import socket
import ssl
import zlib
from dataclasses import dataclass, field
from urllib.parse import urljoin

import dns.asyncresolver
import dns.exception
import dns.resolver
import h11

from .validation import Target, checked, public_ip

MAX_BODY = 1_048_576
MAX_HEADERS = 32_768
OPERATION = 3.0
TOTAL = 10.0
VT = "https://www.virustotal.com"
REDIRECTS = (301, 302, 303, 307, 308)


class Failure(Exception):
    """Only stable codes, never server-supplied text."""


@dataclass
class Page:
    target: Target
    status: int
    headers: dict[str, list[str]] = field(default_factory=dict)
    body: bytes = b""
    tls: str = ""
    partial: bool = False

    def header(self, name: str) -> str:
        return self.headers.get(name, [""])[0]


async def query(name: str, kind: str) -> list[str]:
    try:
        async with asyncio.timeout(OPERATION):
            answer = await dns.asyncresolver.resolve(
                name + ".", kind, search=False, lifetime=2.5
            )
            return [rr.to_text() for rr in answer]
    except dns.resolver.NXDOMAIN:
        if kind not in ("A", "AAAA"):
            return []
        raise Failure("dns") from None
    except dns.resolver.NoAnswer:
        return []
    except (TimeoutError, dns.exception.Timeout):
        raise Failure("timeout") from None
    except (dns.exception.DNSException, OSError, ValueError):
        raise Failure("dns") from None


async def resolve(
    target: Target, answers: dict[str, list[str]] | None = None
) -> list[str]:
    if target.literal:
        return [public_ip(target.host)]
    # An incomplete address family is not permission to fall back to the other.
    results = await asyncio.gather(
        query(target.host, "A"), query(target.host, "AAAA"), return_exceptions=True
    )
    addresses = []
    for records in results:
        if isinstance(records, BaseException):
            raise records
        for record in records:
            try:
                addresses.append(public_ip(record))
            except ValueError:
                raise Failure("blocked") from None
    if not addresses:
        raise Failure("dns")
    if answers is not None:
        for kind, records in zip(("A", "AAAA"), results):
            if isinstance(records, list):
                answers[kind] = records
    return addresses


async def dial(
    ip: str, target: Target
) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
    """Numeric sockaddr only. TLS gets the DNS name solely for SNI and verification."""
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    socket.inet_pton(family, public_ip(ip))
    sock = socket.socket(family, socket.SOCK_STREAM)
    sock.setblocking(False)
    try:
        await asyncio.get_running_loop().sock_connect(sock, (ip, target.port))
        if target.scheme == "https":
            return await asyncio.open_connection(
                sock=sock,
                ssl=ssl.create_default_context(),
                server_hostname=target.host,
                ssl_handshake_timeout=OPERATION,
            )
        return await asyncio.open_connection(sock=sock)
    except BaseException:
        sock.close()
        raise


def certificate(writer: asyncio.StreamWriter) -> str:
    channel = writer.get_extra_info("ssl_object")
    if not channel:
        return ""
    cert = channel.getpeercert()
    issuer = ", ".join(
        v
        for row in cert.get("issuer", ())
        for k, v in row
        if k in ("organizationName", "commonName")
    )
    names = ", ".join(
        v for k, v in cert.get("subjectAltName", ()) if k in ("DNS", "IP Address")
    )
    return " · ".join(
        [
            channel.version(),
            issuer[:200],
            names[:500],
            cert.get("notBefore", ""),
            cert.get("notAfter", ""),
        ]
    )


def decode_prefix(
    data: bytes, encoding: str, truncated: bool = False
) -> tuple[bytes, bool]:
    """Bound encoded input and decoded output independently, including compressed bombs."""
    truncated = truncated or len(data) > MAX_BODY
    data = data[:MAX_BODY]
    if encoding in ("", "identity"):
        return data, truncated
    if encoding not in ("gzip", "deflate"):
        raise Failure("encoding")
    decoder = zlib.decompressobj(31 if encoding == "gzip" else 15)
    output = decoder.decompress(data, MAX_BODY)
    if decoder.unused_data:
        raise Failure("encoding")
    if (
        truncated
        or decoder.unconsumed_tail
        or (not decoder.eof and len(output) == MAX_BODY)
    ):
        return output, True
    if not decoder.eof:
        raise Failure("encoding")
    return output, False


def decode(data: bytes, encoding: str) -> bytes:
    body, partial = decode_prefix(data, encoding)
    if partial:
        raise Failure("size")
    return body


def finish(page: Page, data: bytearray, truncated: bool) -> Page:
    page.body, page.partial = decode_prefix(
        bytes(data),
        ",".join(page.headers.get("content-encoding", [])).lower(),
        truncated,
    )
    return page


async def exchange(target: Target, ip: str, key: str = "") -> Page:
    reader, writer = await dial(ip, target)
    try:
        tls = certificate(writer)
        client = h11.Connection(h11.CLIENT, max_incomplete_event_size=MAX_HEADERS)
        headers = [
            ("Host", target.authority),
            ("User-Agent", "VerificarSite/1.0"),
            ("Connection", "close"),
            ("Accept-Encoding", "gzip, deflate"),
        ]
        if key:
            if target.origin != VT or not target.path.startswith("/api/v3/domains/"):
                raise Failure("blocked")
            headers.append(("x-apikey", key))
        path = target.path if target.path.startswith("/") else "/" + target.path
        writer.write(
            client.send(h11.Request(method="GET", target=path, headers=headers)) or b""
        )
        writer.write(client.send(h11.EndOfMessage()) or b"")
        await writer.drain()
        page = None
        data = bytearray()
        received = 0
        while True:
            event = client.next_event()
            if event is h11.NEED_DATA:
                chunk = await reader.read(16384)
                received += len(chunk)
                if received > MAX_BODY + 2 * MAX_HEADERS:
                    if page:
                        return finish(page, data, True)
                    raise Failure("size")
                client.receive_data(chunk)
            elif isinstance(event, h11.Response):
                page = Page(target, event.status_code, tls=tls)
                for name, value in event.headers:
                    page.headers.setdefault(name.decode("ascii").lower(), []).append(
                        value.decode("latin1")
                    )
                if page.status in REDIRECTS:
                    return page
            elif isinstance(event, h11.Data):
                available = MAX_BODY - len(data)
                data.extend(event.data[:available])
                if len(event.data) > available and page:
                    return finish(page, data, True)
            elif isinstance(event, h11.EndOfMessage) and page:
                return finish(page, data, False)
            elif not isinstance(event, h11.InformationalResponse):
                raise Failure("response")
    finally:
        writer.close()


async def fetch(
    raw: str,
    chain: list[Page] | None = None,
    *,
    follow: bool = True,
    key: str = "",
    answers: dict[str, list[str]] | None = None,
) -> Page:
    try:
        async with asyncio.timeout(TOTAL):
            for hop in range(6):
                target = checked(raw)
                if key and (follow or target.origin != VT):
                    raise Failure("blocked")
                ips = await resolve(target, answers if hop == 0 else None)
                async with asyncio.timeout(OPERATION):
                    page = await exchange(target, ips[0], key)
                if chain is not None:
                    chain.append(page)
                if page.status not in REDIRECTS:
                    return page
                location = page.header("location")
                if (
                    not follow
                    or hop == 5
                    or not location
                    or len(page.headers["location"]) != 1
                ):
                    raise Failure("redirect")
                if any(ord(c) < 32 for c in location):
                    raise Failure("blocked")
                raw = urljoin(target.url, location)
    except TimeoutError:
        raise Failure("timeout") from None
    except ssl.SSLCertVerificationError as exc:
        raise Failure("certificate", exc.verify_code) from None
    except ssl.SSLError:
        raise Failure("tls") from None
    except ValueError:
        raise Failure("blocked") from None
    except (OSError, h11.ProtocolError, zlib.error, EOFError, OverflowError):
        raise Failure("response") from None
    raise Failure("redirect")
