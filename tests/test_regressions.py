import pytest

from url_validation import normalize_public_url


@pytest.mark.parametrize(
    "host",
    [
        "127.1",
        "0x7f.1",
        "127.0.0.1.nip.io",
        "１２７.0.0.1",
        "[64:ff9b::7f00:1]",
        "exa mple.com",
    ],
)
def test_reject_ambiguous_or_internal(host):
    with pytest.raises(ValueError):
        normalize_public_url("http://" + host)


def test_idn_is_visible():
    assert normalize_public_url("https://аррӏе.com").startswith("https://xn--")


def test_bare_port_parsing():
    assert (
        normalize_public_url("portal.testsite.com:443/a")
        == "https://portal.testsite.com:443/a"
    )
    assert (
        normalize_public_url("portal.testsite.com/x:y")
        == "https://portal.testsite.com/x:y"
    )
    for name in (
        "w" * 2000 + ":bad",
        "a" + "." * 1999 + ":bad",
        "mailto:foo@example.org",
        "javascript:123",
    ):
        with pytest.raises(ValueError):
            normalize_public_url(name)
