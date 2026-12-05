# deps: []
# libs: []
# target: CP
"""Read-only local Linux socket inventory. No probing or connection attempts."""
from pathlib import Path
import socket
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
