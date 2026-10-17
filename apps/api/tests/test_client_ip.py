import pytest

from aegis_api.client_ip import resolve_client_ip


def scope(peer, chain=None):
    return {
        "type": "http",
        "client": (peer, 1234),
        "headers": [] if chain is None else [(b"x-forwarded-for", chain.encode())],
    }


@pytest.mark.parametrize("chain", ["1.2.3.4", "garbage", "1.2.3.4, 10.0.0.1"])
def test_untrusted_peer_ignores_forwarded_headers(chain):
    assert resolve_client_ip(scope("192.0.2.1", chain), []) == "192.0.2.1"
    assert resolve_client_ip(scope("192.0.2.1", chain), ["10.0.0.0/8"]) == "192.0.2.1"


def test_walk_from_right_not_left():
    assert (
        resolve_client_ip(
            scope("10.0.0.2", "1.2.3.4, 192.0.2.1, 10.0.0.1"), ["10.0.0.0/8"]
        )
        == "192.0.2.1"
    )


@pytest.mark.parametrize(
    "chain", ["bad, 192.0.2.1", "", "fe80::1%eth0", ",".join(["1.1.1.1"] * 33)]
)
def test_invalid_chain_falls_back_to_peer(chain):
    assert resolve_client_ip(scope("10.0.0.2", chain), ["10.0.0.0/8"]) == "10.0.0.2"


def test_ipv6_and_mapped_addresses():
    assert (
        resolve_client_ip(scope("2001:db8::1", "2001:db9::2"), ["2001:db8::/32"])
        == "2001:db9::2"
    )
    assert resolve_client_ip(scope("::ffff:192.0.2.1"), []) == "192.0.2.1"


def test_duplicate_headers_rejected():
    s = scope("10.0.0.2", "192.0.2.1")
    s["headers"].append((b"x-forwarded-for", b"192.0.2.2"))
    assert resolve_client_ip(s, ["10.0.0.0/8"]) == "10.0.0.2"
