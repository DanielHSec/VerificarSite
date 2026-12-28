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
