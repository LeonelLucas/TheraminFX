# Security and limitations

The current serial bridge binds `0.0.0.0:7000`, accepts one client at a time and forwards bytes without authentication or TLS. Use only on a trusted local machine/network, restrict inbound access with the host firewall, and do not forward this port to the internet. A malicious client could occupy the connection or send display commands. A future revision should authenticate peers and restrict listening interfaces while preserving Docker reachability.

Compose mounts writable recordings and FX data, and read-only WSLg sockets and ALSA configuration. Read-only socket mounts do not prevent communication through those sockets. The image does not declare a non-root user, dropped capabilities or a read-only root filesystem. The launcher uses ExecutionPolicy Bypass for its scripts; inspect scripts before running. Python requirements and apt dependencies are not version locked. Do not treat the current deployment as a hardened sandbox.

Do not commit personal recordings, credentials or local backups. Review tracked FX presets before publishing. The folder bridge opens a fixed recordings directory, not an arbitrary path supplied by a client. No security audit or penetration test has been performed for this documentation.
