# Lab 04 — Networking & Reverse Proxy

So far the stack speaks plain HTTP. This lab turns on local HTTPS,
installs Caddy's root certificate so your browser trusts it, and
proves that the proxy is the only door into the stack.

## Steps

1. **Swap in the HTTPS Caddyfile:** `cp
   labs/04-reverse-proxy/Caddyfile.https Caddyfile`, then
   `docker compose exec caddy caddy reload`. No rebuild — the
   Caddyfile is a bind mount, and Caddy reloads it live.
   Without the `http://` prefix, Caddy enables automatic HTTPS
   and issues certificates from its own internal CA for the
   `.localhost` names. No public domain, no DNS, no cost.
2. **Install the root CA:** copy it out of the container
   (`docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt`)
   and install it in your operating system's trust store. Then
   delete the copy — it is a trust anchor, and it does not belong
   in git.
3. **Prove HTTPS works:** `curl https://notes.localhost/health`
   with no `-k` flag, because your OS now trusts the certificate.
   Plain HTTP returns 308 and redirects to HTTPS.
4. **Prove the proxy is the only door:** the app, Kuma, and
   Postgres answer nothing directly on the host. `docker compose
   ps` shows published ports only on `homelab-caddy`.

## The lesson

- **A reverse proxy terminates TLS and routes by hostname.**
  Caddy listens on 443, proves its identity, decrypts the
  request, and forwards it to the right container. The
  containers never see TLS — and never need to.
- **Automatic HTTPS has two halves: issuance and trust.** Caddy
  issues the certificate itself for `.localhost` names. Trust
  is your job: installing the root CA. On a public domain the
  same two halves are Let's Encrypt issuance and the public
  trust stores already in your browser.
- **The redirect is the policy.** HTTP on port 80 exists only
  to send browsers to HTTPS.
- **The internal network is the security boundary.** Nothing
  except Caddy publishes a port. If a service is not behind
  the proxy, it is not reachable.

The full lab is in [labs/04-reverse-proxy/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/04-reverse-proxy/README.md).

Next: [Lab 05 — Updates & Maintenance](Lab-05-Updates-and-Maintenance)
