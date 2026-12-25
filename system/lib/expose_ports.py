# deps: []
# libs: []
# target: CP
"""Read-only local Linux socket inventory. No probing or connection attempts."""
from pathlib import Path
import socket
import ipaddress
import sys

MAX_ROWS = 4000
# Conventional labels supplement the OS service database. They identify
# port assignments, not the actual process or application on a socket.
COMMON = {
    ("tcp", 22): "ssh", ("tcp", 80): "http", ("tcp", 443): "https",
    ("tcp", 3306): "mysql/mariadb", ("tcp", 5432): "postgresql",
    ("tcp", 6379): "redis", ("tcp", 8080): "http-alt",
    ("tcp", 11434): "ollama (conventional)", ("udp", 5353): "mdns",
    ("tcp", 1883): "mqtt", ("tcp", 8883): "mqtt-tls",
}


def service_label(protocol, port):
    if (protocol, port) in COMMON:
        return COMMON[(protocol, port)]
    try:
        return socket.getservbyport(port, protocol)
    except OSError:
        return "unknown"


def parse_socket_table(lines, protocol, family):
    result = set()
    for line in lines:
        parts = line.split()
        if len(parts) < 4:
            continue
        if protocol == "tcp" and parts[3] != "0A":
            continue
        try:
            address, port = parts[1].split(":")
            port = int(port, 16)
            raw = bytes.fromhex(address)
            if not port or not 1 <= port <= 65535 or len(raw) != (4 if family == 4 else 16):
                continue
            if sys.byteorder == "little":
                raw = b"".join(raw[i:i+4][::-1] for i in range(0, len(raw), 4))
            ip = socket.inet_ntop(socket.AF_INET if family == 4 else socket.AF_INET6, raw)
        except (ValueError, OSError):
            continue
        result.add((protocol, port, family, ip))
    return result


def port_lines(proc_root="/proc/net"):
    rows = set()
    unavailable = []
    truncated = False
    for name, protocol, family in (("tcp", "tcp", 4), ("tcp6", "tcp", 6),
                                   ("udp", "udp", 4), ("udp6", "udp", 6)):
        try:
            with (Path(proc_root) / name).open(encoding="ascii") as stream:
                next(stream, None)
                for i, line in enumerate(stream):
                    if i >= MAX_ROWS:
                        truncated = True
                        break
                    rows.update(parse_socket_table((line,), protocol, family))
        except (OSError, UnicodeError):
            unavailable.append(name)
    lines = ["Local TCP listeners and bound UDP sockets",
             "Service labels are conventional, not process identification.",
             "PROTO   PORT  LOCAL ADDRESS                            LABEL"]
    for protocol, port, family, ip in sorted(rows)[:MAX_ROWS]:
        lines.append("%-5s %6d  %-39s  %s" %
                     (protocol.upper(), port, ip, service_label(protocol, port)))
    if not rows:
        lines.append("No sockets observed." if not unavailable else "No sockets observed in readable tables.")
    if unavailable:
        lines.append("Unavailable tables: " + ", ".join(unavailable))
    if truncated or len(rows) > MAX_ROWS:
        lines.append("Inventory truncated; not a complete port availability check.")
    return lines


def local_ipv4(fib_path="/proc/net/fib_trie"):
    """Read Linux local address routes, including secondary interface addresses."""
    addresses = set()
    candidate = None
    try:
        with Path(fib_path).open(encoding="ascii") as stream:
            for line in stream:
                value = line.strip()
                if value.startswith("|-- "):
                    try:
                        candidate = ipaddress.IPv4Address(value[4:].strip())
                    except ValueError:
                        candidate = None
                elif value == "/32 host LOCAL" and candidate is not None:
                    if not candidate.is_unspecified and not candidate.is_multicast:
                        addresses.add(candidate)
                    candidate = None
                elif not value.startswith("/"):
                    candidate = None
    except (OSError, UnicodeError):
        pass
    return tuple(str(ip) for ip in sorted(addresses, key=lambda ip: (ip.is_loopback, int(ip))))


def endpoint_urls(endpoint, addresses):
    """Project actual bind addresses. Never infer NAT/public reachability."""
    if type(endpoint) is not dict or endpoint.get("scheme") not in ("http", "https"):
        return ()
    scheme, port = endpoint["scheme"], endpoint.get("port")
    if type(port) is not int or not 1 <= port <= 65535:
        return ()
    try:
        bind = ipaddress.ip_address(endpoint.get("bind_ip"))
    except ValueError:
        return ()
    if endpoint.get("authenticated") is True and type(endpoint.get("host")) is str:
        return (scheme + "://" + endpoint["host"] + ("" if port == (443 if scheme == "https" else 80) else ":" + str(port)),)
    if endpoint.get("authenticated") is True and type(endpoint.get("hosts")) is list:
        addresses = endpoint["hosts"]
    names = addresses if bind.is_unspecified and bind.version == 4 else (str(bind),)
    result = []
    for name in names:
        try:
            ip = ipaddress.ip_address(name)
        except ValueError:
            continue
        if ip.is_unspecified or ip.is_multicast or ip.version != bind.version:
            continue
        host = "[" + str(ip) + "]" if ip.version == 6 else str(ip)
        url = scheme + "://" + host + ("" if port == (80 if scheme == "http" else 443) else ":" + str(port))
        if url not in result:
            result.append(url)
    return tuple(result)
