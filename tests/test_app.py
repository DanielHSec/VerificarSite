import json
from unittest.mock import patch

import pytest

from verificarsite import cli, web

API = "/api/v1/analises"


@pytest.fixture
def client():
    web.recent.clear()
    return web.app.test_client()


def test_home(client):
    response = client.get("/")
    assert b"VerificarSite" in response.data
    assert "unsafe-inline" not in response.headers["Content-Security-Policy"]
    for name in (
        "X-Content-Type-Options",
        "Referrer-Policy",
        "Cross-Origin-Resource-Policy",
    ):
        assert name in response.headers


def test_invalid_and_foreign(client):
    with patch("verificarsite.engine.visit") as visit:
        assert client.post(API, json={"url": "127.1"}).status_code == 422
        assert (
            client.post(
                API, json={}, headers={"Origin": "https://other.test"}
            ).status_code
            == 403
        )
        assert (
            client.post(
                API, json={}, headers={"Sec-Fetch-Site": "cross-site"}
            ).status_code
            == 403
        )
        assert client.post(API, data={"url": "site.test"}).status_code == 400
        assert client.post(API, json={"url": "x" * 17000}).status_code == 413
        assert client.get("/", headers={"Host": "outsider.test"}).status_code == 400
        visit.assert_not_called()


def test_no_internal_detail(client):
    with patch.object(web, "analyze", side_effect=RuntimeError("PRIVATE")):
        reply = client.post(API, json={"url": "site.test"})
        assert reply.status_code == 500 and b"PRIVATE" not in reply.data


def test_parity(client, capsys):
    raw = "https://nome:secret@site.test/path?token=abc"
    with (
        patch("sys.argv", ["verificarsite", raw, "--json"]),
        patch("verificarsite.network.query") as dns,
    ):
        assert cli.main() == 1
        data = client.post(API, json={"url": raw}).get_json()
        assert json.loads(capsys.readouterr().out) == data
        assert "secret" not in str(data) and "token=abc" not in str(data)
        dns.assert_not_called()


def test_rate_limit_and_slots(client):
    with patch.object(web.slots, "acquire", return_value=False):
        assert (
            client.post(API, json={"url": "site.test"}).get_json()["error"]["code"]
            == "busy"
        )
    for _ in range(19):
        client.post(API, json={})
    assert client.post(API, json={}).status_code == 429
