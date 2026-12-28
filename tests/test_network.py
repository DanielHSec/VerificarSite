import asyncio
import gzip
import ssl
from unittest.mock import patch

import pytest

from verificarsite import network as net
from verificarsite.validation import checked

START = "https://portal.publico.com.br"
PUBLIC = "93.184.216.34"


@pytest.mark.parametrize(
    "raw",
    [
        "ftp://publico.com.br",
        "http://publico.com.br:8080",
        "https://x:y@publico.com.br",
        "http://2130706433",
        "http://0177.0.0.1",
        "http://0x7f000001",
        "http://127.1",
        "http://１２３.4.5.6",
        "http://127.0.0.1.nip.io",
        "http://[::1]",
        "http://[fe80::1%25eth0]",
        "http://[::ffff:8.8.8.8]",
        "http://[64:ff9b:1::1]",
        "http://[2002:0808:0808::1]",
        "http://[2001:0000::1]",
        "http://[fc00::1]",
        "http://[ff02::1]",
        "http://[fec0::1]",
        "http://169.254.169.254",
        "http://168.63.129.16",
        "http://10.1.2.3",
        "http://192.168.0.1",
        "http://172.31.255.255",
        "http://100.64.1.1",
        "http://224.0.0.1",
        "http://0.0.0.0",
        "http://240.1.1.1",
        "http://192.0.2.1",
        "http://host.local",
        "http://x.test",
        "http://[::1]other.com",
        "http://publico.com.br\\@127.0.0.1",
        "http://%31%32%37.1",
    ],
)
def test_no_io(raw):
    with patch.object(net, "dial") as dial, patch.object(net, "query") as query:
        with pytest.raises(net.Failure, match="blocked"):
            asyncio.run(net.fetch(raw))
        dial.assert_not_called()
        query.assert_not_called()


@pytest.mark.parametrize(
    "extra", [["::1"], ["fd00::1"], ["169.254.169.254"], net.Failure("dns")]
)
def test_mixed_dns_or_incomplete(extra):
    with (
        patch.object(net, "query", side_effect=[[PUBLIC], extra]),
        patch.object(net, "dial") as dial,
    ):
        with pytest.raises(net.Failure):
            asyncio.run(net.fetch(START))
        dial.assert_not_called()


def redirect(url):
    return net.Page(checked(START), 302, {"location": [url], "set-cookie": ["id=x"]})


@pytest.mark.parametrize(
    "location",
    [
        "http://127.0.0.1",
        "//[::1]",
        "https://a:b@domain.com",
        "http://other.com:81",
        "file:///etc/passwd",
        "//localhost",
        "/next",
    ],
)
def test_redirect_and_rebinding(location):
    with (
        patch.object(net, "query", side_effect=[[PUBLIC], [], ["127.0.0.1"], []]),
        patch.object(net, "exchange", return_value=redirect(location)) as exchange,
    ):
        with pytest.raises(net.Failure, match="blocked"):
            asyncio.run(net.fetch(START))
        exchange.assert_awaited_once_with(checked(START), PUBLIC, "")


def test_redirect_cap():
    with (
        patch.object(net, "resolve", return_value=[PUBLIC]),
        patch.object(net, "exchange", return_value=redirect("/")) as x,
    ):
        with pytest.raises(net.Failure, match="redirect"):
            asyncio.run(net.fetch(START))
        assert x.await_count == 6


def test_pin_and_sni():
    async def run():
        loop = asyncio.get_running_loop()
        with (
            patch.object(loop, "sock_connect") as connect,
            patch.object(loop, "getaddrinfo") as lookup,
            patch("asyncio.open_connection", return_value=(None, None)) as streams,
            patch("socket.socket") as sock,
        ):
            await net.dial(PUBLIC, checked(START))
            connect.assert_awaited_once_with(sock.return_value, (PUBLIC, 443))
            lookup.assert_not_called()
            params = streams.call_args.kwargs
            assert params["server_hostname"] == "portal.publico.com.br"
            assert (
                params["ssl"].check_hostname
                and params["ssl"].verify_mode == ssl.CERT_REQUIRED
            )

    asyncio.run(run())


def test_http_fixture_only_in_test(monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
    requests = []

    async def handler(reader, writer):
        requests.append(await reader.readuntil(b"\r\n\r\n"))
        if len(requests) == 1:
            writer.write(
                b"HTTP/1.1 302 Found\r\nSet-Cookie: a=b\r\nLocation: /next\r\n\r\n"
            )
        else:
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Encoding: gzip\r\n\r\n"
                + gzip.compress(b"<p>fixture</p>")
            )
        await writer.drain()
        writer.close()

    async def run():
        async with await asyncio.start_server(handler, "127.0.0.1", 0) as server:

            async def local(ip, target):
                assert ip == PUBLIC and target.port == 80
                return await asyncio.open_connection(*server.sockets[0].getsockname())

            with (
                patch.object(net, "dial", local),
                patch.object(net, "query", side_effect=[[PUBLIC], [], [PUBLIC], []]),
            ):
                return await net.fetch("http://portal.publico.com.br")

    assert asyncio.run(run()).body == b"<p>fixture</p>"
    assert len(requests) == 2 and b"GET /next HTTP/1.1" in requests[1]
    for req in requests:
        assert (
            b"Host: portal.publico.com.br" in req
            and b"Cookie:" not in req
            and b"Authorization" not in req
        )


def test_compression_limits():
    for data, kind in [
        (b"x" * (net.MAX_BODY + 1), "identity"),
        (gzip.compress(b"0" * (net.MAX_BODY + 1)), "gzip"),
        (gzip.compress(b"one") + gzip.compress(b"two"), "gzip"),
        (b"", "br"),
    ]:
        with pytest.raises(net.Failure):
            net.decode(data, kind)


def test_deadline(monkeypatch):
    monkeypatch.setattr(net, "TOTAL", 0.01)

    async def slow(*args):
        await asyncio.sleep(1)

    with (
        patch.object(net, "resolve", slow),
        pytest.raises(net.Failure, match="timeout"),
    ):
        asyncio.run(net.fetch(START))


@pytest.mark.parametrize(
    "raw",
    [
        "mailto:xx@foo.com",
        "javascript:12@site.com",
        "data:text/plain,data",
        "file:///host.com",
        "//host.com",
    ],
)
def test_only_web_schemes(raw):
    with pytest.raises(ValueError):
        checked(raw)


def test_api_key_is_never_forwarded():
    with (
        patch.object(net, "resolve", return_value=[PUBLIC]),
        patch.object(net, "exchange", return_value=redirect(START)) as exchange,
    ):
        with pytest.raises(net.Failure, match="blocked"):
            asyncio.run(net.fetch(START, key="fixture", follow=False))
        exchange.assert_not_called()
        with pytest.raises(net.Failure, match="redirect"):
            asyncio.run(
                net.fetch(
                    net.VT + "/api/v3/domains/domain.test", key="fixture", follow=False
                )
            )
        assert exchange.await_count == 1


def test_operation_timer(monkeypatch):
    monkeypatch.setattr(net, "OPERATION", 0.01)

    async def stalled(*args):
        await asyncio.sleep(1)

    with (
        patch.object(net, "resolve", return_value=[PUBLIC]),
        patch.object(net, "exchange", stalled),
        pytest.raises(net.Failure, match="timeout"),
    ):
        asyncio.run(net.fetch(START))


def test_rejected_certificate():
    error = ssl.SSLCertVerificationError("private error text")
    error.verify_code = 10
    with (
        patch.object(net, "resolve", return_value=[PUBLIC]),
        patch.object(net, "exchange", side_effect=error),
        pytest.raises(net.Failure) as exc,
    ):
        asyncio.run(net.fetch(START))
    assert exc.value.args == ("certificate", 10)


@pytest.mark.parametrize("encoding", ["identity", "gzip"])
def test_bounded_prefix_preserves_response(encoding):
    body = b"<title>Portal</title>" + b"x" * net.MAX_BODY
    payload = gzip.compress(body) if encoding == "gzip" else body

    async def exercise():
        reader = asyncio.StreamReader()
        reader.feed_data(
            b"HTTP/1.1 200 OK\r\nContent-Encoding: "
            + encoding.encode()
            + b"\r\nContent-Type: text/html\r\n\r\n"
            + payload
        )
        reader.feed_eof()
        from unittest.mock import AsyncMock, Mock

        writer = Mock(drain=AsyncMock())
        with (
            patch.object(net, "dial", return_value=(reader, writer)),
            patch.object(net, "certificate", return_value="TLSv1.3"),
        ):
            return await net.exchange(checked(START), PUBLIC)

    page = asyncio.run(exercise())
    assert page.partial and len(page.body) == net.MAX_BODY
    assert page.header("content-type") == "text/html" and page.tls == "TLSv1.3"
    assert page.body.startswith(b"<title>Portal</title>")
