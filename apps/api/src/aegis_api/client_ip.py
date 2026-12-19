"""One client identity policy, applied before limits and audit attribution."""

from ipaddress import IPv4Address, IPv6Address, ip_address, ip_network

from starlette.datastructures import Headers
from starlette.types import Scope

Address = IPv4Address | IPv6Address


def address(value: str) -> Address:
    if "%" in value:
        raise ValueError("Scoped addresses are not client identities")
    parsed = ip_address(value)
    return (
        parsed.ipv4_mapped
        if isinstance(parsed, IPv6Address) and parsed.ipv4_mapped
        else parsed
    )


def contains(value: Address, cidrs: list[str]) -> bool:
    return any(value in ip_network(cidr, strict=False) for cidr in cidrs)


def resolve_client_ip(scope: Scope, trusted: list[str]) -> str:
    # ASGI-only state installed by the explicitly configured authenticated edge.
    # No HTTP header can directly populate this state; ordinary XFF rules below
    # retain their empty-default/direct-peer behavior.
    edge = scope.get("state", {}).get("authenticated_edge_ip")
    if edge is not None:
        return str(address(edge))
    try:
        peer = address(scope["client"][0])
    except (ValueError, TypeError, KeyError):
        return "unknown"
    if not contains(peer, trusted):
        return str(peer)
    headers = Headers(scope=scope).getlist("x-forwarded-for")
    # Reject ambiguous/oversized chains as a whole, never skip invalid hops.
    if len(headers) != 1 or len(headers[0]) > 2048:
        return str(peer)
    parts = headers[0].split(",")
    if len(parts) > 32:
        return str(peer)
    try:
        chain = [address(part.strip()) for part in parts]
    except ValueError:
        return str(peer)
    for hop in reversed(chain):
        if not contains(hop, trusted):
            return str(hop)
    return str(peer)
