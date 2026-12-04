# Glossary

- **Bind mount** — A path on your laptop mounted into a
  container. You own the files; you edit them in your editor.
  The Caddyfile is a bind mount.
- **Container** — A running process with its own filesystem,
  network, and environment, started from an image. Gone when
  it exits.
- **Healthcheck** — A command Docker runs inside a container to
  decide whether it is actually working, not just running.
  Compose can wait on it before starting the next service.
- **Image** — The frozen template a container starts from.
  Built by `docker build`, stored in a registry, pulled by
  `docker pull`. Deleting a container never deletes its image.
- **Named volume** — Docker-managed storage, named in the
  Compose file. The database lives in one. Survives `down`,
  destroyed by `down -v`.
- **Project name** — The prefix Compose puts on containers,
  networks, and volumes. This stack sets `name: homelab`, so
  the database volume is `homelab_pgdata`.
- **Restart policy** — What Docker does when a container exits.
  `unless-stopped` means "always restart, unless a human
  deliberately stopped it".
- **Reverse proxy** — A service that listens on the public
  ports and forwards requests to the right container by
  hostname. Caddy is this stack's reverse proxy.
- **Service** — One entry in a Compose file: an image, its
  environment, its volumes, its network. One service usually
  runs one container.
- **Volume** — Persistent storage for a container. Without one,
  everything a container writes dies with it.

Next: [Troubleshooting](Troubleshooting)
