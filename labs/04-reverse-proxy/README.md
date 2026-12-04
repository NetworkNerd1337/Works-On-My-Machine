# Lab 04 — Networking & reverse proxy

So far the stack speaks plain HTTP, and only because you told curl
where to find it. This lab turns on local HTTPS, installs Caddy's
root certificate so your browser trusts it, and proves that the
proxy is the only door into the stack.

## What you will do

1. Swap in the HTTPS Caddyfile and reload Caddy — no rebuild.
2. Install Caddy's local root CA in your operating system.
3. Prove HTTP redirects to HTTPS and the hostnames answer over TLS.
4. Prove nothing else on the stack is reachable from the host.

## Steps

### 1. Look at the HTTPS Caddyfile

```bash
cat labs/04-reverse-proxy/Caddyfile.https
```

It is the same two hostnames, without the `http://` prefix:

```
notes.localhost {
	reverse_proxy notes:8000
}

kuma.localhost {
	reverse_proxy uptime-kuma:3001
}
```

Without a scheme, Caddy enables automatic HTTPS. For a
`.localhost` hostname it issues the certificate from its own
internal CA — no public domain, no DNS, no ACME, no cost. That
is the right call for a homelab: the certificate is real TLS, and
the trust problem is solved locally instead of publicly.

Swap it in and reload:

```bash
cp labs/04-reverse-proxy/Caddyfile.https Caddyfile
docker compose exec caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile
```

Expected: `{"level":"info","msg":"config is unchanged"}` is a
failure of imagination — you should see a reload confirmation.
If Caddy prints an error instead, the Caddyfile has a typo;
`caddy validate` (Lab 03, step 4) catches it before a reload.

### 2. Install the root CA

Caddy's internal CA lives in the `caddy-data` volume. Copy the
root certificate out of the container:

```bash
docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt ./root.crt
```

Now install it in your operating system's trust store:

- **macOS:** double-click `root.crt`, add it to the login
  keychain, then set it to "Always Trust". Or from the terminal:
  `sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain root.crt`.
- **Windows:** double-click `root.crt` → Install Certificate →
  Local Machine → Place all certificates in the following store →
  Trusted Root Certification Authorities.
- **Linux:** `sudo cp root.crt /usr/local/share/ca-certificates/caddy-root.crt && sudo update-ca-certificates`.

Then delete `root.crt` from the repo directory — it is a copy of
a private trust anchor, and it does not belong in git.

This is the one manual step in the whole series that touches
your machine outside Docker, and it is worth understanding: your
browser trusts a certificate because it trusts the authority
that signed it. For a public site that authority is a company
like Let's Encrypt. For your homelab, the authority is Caddy on
your laptop — and you just told your operating system to trust
it. That trust is scoped to your machine; nobody else's browser
trusts your Caddy.

### 3. Prove HTTPS works

```bash
curl --resolve notes.localhost:443:127.0.0.1 https://notes.localhost/health
```

Expected: `{"status": "ok", "version": "1.0.0"}` — with no `-k`
flag, because your operating system now trusts the certificate.
If curl still complains about the certificate, the CA is not
installed yet (or curl is reading a different trust store —
on macOS, command-line curl uses the System keychain; install
there, not only in login).

And the redirect:

```bash
curl --resolve notes.localhost:80:127.0.0.1 -o /dev/null -w "%{http_code} -> %{redirect_url}\n" http://notes.localhost/health
```

Expected: `308 -> https://notes.localhost/health`. Plain HTTP
no longer serves anything — it only points at HTTPS.

### 4. Prove the proxy is the only door

```bash
curl --max-time 2 http://localhost:8000/health || echo "notes is not reachable directly"
curl --max-time 2 http://localhost:3001/ || echo "kuma is not reachable directly"
curl --max-time 2 http://localhost:5432/ || echo "postgres is not reachable directly"
docker compose ps --format '{{.Name}} {{.Ports}}'
```

Expected: the three `|| echo` lines all print, and `ps` shows
published ports only on `homelab-caddy` (80 and 443). The other
services have no published ports at all — they are only on the
internal Compose network, where Docker's DNS lets them find each
other by service name.

## What just happened

- **A reverse proxy terminates TLS and routes by hostname.**
  Caddy listens on 443, proves its identity with a certificate,
  decrypts the request, and forwards it to the right container
  over the internal network. The containers never see TLS — and
  never need to.
- **Automatic HTTPS has two halves: issuance and trust.** Caddy
  issues the certificate itself for `.localhost` names. Trust is
  your job: installing the root CA. On a public domain the same
  two halves are Let's Encrypt issuance and the public trust
  stores already in your browser.
- **The redirect is the policy.** HTTP on port 80 exists only to
  send browsers to HTTPS. A stack that serves the app over both
  HTTP and HTTPS has not actually turned on HTTPS.
- **The internal network is the security boundary.** Nothing
  except Caddy publishes a port. If a service is not behind the
  proxy, it is not reachable — which is why the database has no
  published port and never will.

## Troubleshooting

- `curl: (60) SSL certificate problem` after installing the CA —
  the CA went into the wrong store (login keychain instead of
  System on macOS), or the shell needs a restart. Verify with
  `curl -v` and read the issuer line.
- `caddy reload` fails with `unknown directive` — the Caddyfile
  has a typo, or you copied the file while an editor had it open
  mid-save. Run `caddy validate` inside the container first.
- `curl: (7) Failed to connect to 127.0.0.1 port 443` — Caddy
  did not reload the new file, or the container is not running.
  `docker compose ps` and `docker compose logs caddy` tell you
  which.
- The browser still warns after installing the CA — browsers
  cache certificate decisions. Restart the browser, or open the
  site in a private window.

## Check your work

- [ ] `Caddyfile` is now the HTTPS version (no `http://` prefix on the hostnames)
- [ ] `caddy reload` succeeded
- [ ] `curl https://notes.localhost/health` (with `--resolve :443`) returns `{"status": "ok"}` with no `-k`
- [ ] Plain HTTP returns 308 and redirects to HTTPS
- [ ] Ports 8000, 3001, and 5432 answer nothing directly on the host
- [ ] `docker compose ps` shows published ports only on `homelab-caddy`
- [ ] The root certificate copy is deleted from the repo directory
