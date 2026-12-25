# Interactive SITE Expose sharing

Local-only remains the default. In the ordinary /expose panel, stop a selected
interactive WebEngine instance, press V to choose LOCAL / LAN / PUBLIC, then
S to start. K reissues an invitation (restart; existing session revoked).
No external listener starts on BOOT, regardless of the previous choice.
The operation returns its password once, and status does not contain it.

## Owner provisioning

Before selecting an external visibility, add the following optional object
to the existing interactive instance in config/exposes.json. Keep its base
bind_ip at 127.0.0.1, and retain its site, interactive, port and type fields.

```json
"sharing": {
  "lan": {
    "bind_ip": "192.168.1.25",
    "host": "jeeves-lan.example.net",
    "certfile": "/absolute/path/to/fullchain.pem",
    "keyfile": "/absolute/path/to/privkey.pem"
  },
  "public": {
    "bind_ip": "0.0.0.0",
    "host": "jeeves.example.net",
    "public_ip": "YOUR_PUBLIC_IPV4",
    "certfile": "/absolute/path/to/fullchain.pem",
    "keyfile": "/absolute/path/to/privkey.pem"
  }
}
```

Replace the example interface, DNS names and paths with actual installation
values, including the actual public IPv4 (or omit public_ip if unknown).
One mode or both may be provisioned. The certificate must be valid
and trusted by the intended browser for the selected hostname. The private
key must be accessible to AIGMos and protected from other users. Each mode
uses the existing instance port (default 80 for new WebEngine instances).
An existing port remains unchanged until explicitly edited. HTTPS on port 80
is displayed with its explicit port number. Restart AIGMos after changing owner
configuration; external forwarding/DNS/firewall are not managed by AIGMos.
Use a dedicated hostname, not a shared origin with an unrelated application.
Use a separate TLS certificate per hostname where needed. No self-signed
certificate generation or plaintext external fallback is provided.

LAN selects an explicit RFC1918 interface; requests are accepted only from
RFC1918 peer addresses. This does not control NAT or a router's firewall.
PUBLIC selects 0.0.0.0 (every IPv4 interface) only while explicitly started.
The panel previews this bind and the configured public IPv4/HTTPS host even
while stopped. Behind NAT the public IPv4 is not inferable from a wildcard
socket: configure public_ip (or use the actual global IPv4 as host if the
certificate covers it). A configured IP does not prove internet reachability.

## Invitation and authority

```text
expose.start >jeeves_chat lan
expose.stop >jeeves_chat
expose.start >jeeves_chat public
```

An external start returns a random invitation usable once within ten minutes.
Eight failed attempts invalidate admission until restart. A successful login
sets an opaque per-listener Secure/HttpOnly/SameSite=Strict cookie. The session
expires on the server after eight hours, and stop/restart revokes it. All SITE
assets and panel reads/writes require the session. POST requires a matching
HTTPS Origin; Host is explicitly selected. The invitation is not a general
CS or IAM credential. Do not copy it into chat history or scripts.

The current interactive SITE composition is local AC-off only, and exposes
only its existing selected panel capabilities. AC-enabled interactive
projection remains rejected; existing AC/IAM authenticated Expose paths are
unchanged. This increment does not grant remote tool execution, arbitrary
CS access, or any new role permissions. The sharing mode is not persisted.
The cooperative single-request server does not provide production-grade
public denial-of-service mitigation. Keep PUBLIC limited to controlled tests
until deployment review and end-to-end TLS tests are completed.

Test: `test build`; owner tests must include real TLS with a trusted
certificate, login/replay/restart, unauthorized assets/history and cross-origin
POST rejection. The regression fixture exercises the request gate on an
isolated loopback transport independently of real TLS provisioning.
