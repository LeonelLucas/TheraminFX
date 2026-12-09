# Security

The current serial bridge listens on TCP 7000 and is not authenticated. Use only on a trusted local machine/network, restrict inbound access with Windows Firewall and do not forward the port to the internet. The folder bridge accepts a fixed folder-open request through a shared directory; do not grant untrusted processes write access. Keep dependencies updated and avoid publishing personal recordings, secrets or local backups. Containerization is not a substitute for host access controls. Authentication, least-privilege review and automated security tests are future work.
