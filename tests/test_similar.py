import asyncio
from unittest.mock import patch

import pytest

from verificarsite import cli, similar, web
from verificarsite.network import Failure


def test_only_ns_and_rate():
    with (
        patch(
            "verificarsite.network.query",
            side_effect=[[], ["ns.test"], Failure("timeout")],
        ) as dns,
        patch("verificarsite.network.dial") as dial,
        patch("verificarsite.similar.asyncio.sleep") as sleep,
    ):
        result = asyncio.run(similar.watch("minhaloja.com.br"))
        assert result["coverage"]["total"] == 3
        assert len(result["coverage"]["failed"]) == 1
        assert dns.await_count == 3 and sleep.await_count == 2
        assert all(
            c.args[1] == "NS" and c.args[0].endswith(".com.br")
            for c in dns.await_args_list
        )
        dial.assert_not_called()


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "a" * 300,
        "127.1",
        "http://marca.com",
        "sub.marca.com",
        "user@marca.com",
        "marca.com/x",
        "marca.com:81",
        "marca.local",
        "8.8.8.8",
    ],
)
def test_invalid_brand(bad):
    with pytest.raises(ValueError):
        asyncio.run(similar.watch(bad))


def test_reserved():
    web.recent.clear()
    with (
        patch("verificarsite.network.query") as dns,
        patch(
            "sys.argv", ["verificarsite", "--marca-propria", "minhaloja.test", "--json"]
        ),
    ):
        r = web.app.test_client().post(
            "/api/v1/marca", json={"url": "minhaloja.test", "owner": True}
        )
        assert r.get_json()["verdict"] == "unknown"
        assert cli.main() == 4
        assert (
            web.app.test_client()
            .post("/api/v1/marca", json={"url": "minhaloja.test"})
            .status_code
            == 400
        )
        dns.assert_not_called()
