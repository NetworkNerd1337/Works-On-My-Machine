# Roadmap

Where this series could go next. Nothing here is promised, and
nothing here is a lab yet — each item is a direction, not a
commitment.

## Maybe next

- **A second app on the stack.** The notes app proves the
  pattern; a second real service proves the pattern
  generalizes — one more hostname, one more volume, one more
  backup entry.
- **A public domain, properly.** Lab 04 uses Caddy's local CA.
  The public version — a real domain, DNS, Let's Encrypt, and
  the firewall thinking that comes with exposing a homelab to
  the internet — is a whole lab of its own, and it should be
  taught as a security decision, not a copy-paste.
- **Scheduled backups.** Lab 06 teaches the backup script and
  tells the learner to schedule it. A lab that actually sets up
  the cron job (or systemd timer), proves it ran, and alerts
  when it did not would close that loop.
- **Monitoring that pages you.** Uptime Kuma watches the stack
  in this series. Wiring it to actually notify you — email,
  webhook, push — is the step between "a dashboard" and "I knew
  before my users did".
- **Off-site copies.** The capstone restores from a backup on
  the same disk. The honest next step is a second copy somewhere
  else, and a restore tested from that copy.

## Deliberately not on the roadmap

- **Kubernetes.** CrashLoopBackOff owns it. This series is
  Compose on purpose.
- **More services for their own sake.** The stack stays at four
  services. Every addition has to earn its place by teaching
  something the current four do not.

Next: [Maintaining This Wiki](Maintaining-This-Wiki)
