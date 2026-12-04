# Capstone — The Server Moved

You have a homelab that works, a backup script you have tested,
and a verifier that tells the truth. Now the server dies, and
all you have is the backup file. Move the whole stack to a "new
machine" — this laptop, wiped clean — and prove every service
answers.

## The scenario

Your server is gone. The disk died, the laptop is a different
machine, the cloud bill came due — pick the story you like. What
survives is one file: the newest backup in `backups/`. Everything
else has to be rebuilt from it.

## Steps

1. **Back up first:** `bash tools/backup.sh`. If there is no
   backup, `break-it.sh` will refuse to run — destroying a stack
   with no backup is not a lab, it is data loss.
2. **Break it:** `bash labs/capstone/break-it.sh` stops the
   stack, removes the volumes, and moves `docker-compose.yml`,
   `Caddyfile`, and `.env` aside. From the stack's point of view,
   the server is dead.
3. **Prove the verifier fails:** `bash labs/capstone/verify.sh`
   must fail. A verifier that passes on a dead stack is worse
   than no verifier. Read the failures — each one names a real
   thing that is missing.
4. **Fix it:** `bash labs/capstone/fix-it.sh` restores from the
   newest backup and brings the stack up. Then
   `bash labs/capstone/verify.sh` — all eight checks pass.
5. **Write it up:** fill in the incident report template
   (`labs/capstone/incident-report-template.md`): what happened,
   the timeline, what the backup contained and what it did not,
   what surprised you, and what you would change next time.

## What "done" means

Eight checks, all passing, is what "the server moved and
everything works" means. Not "it looks fine", not "the
containers are up" — the notes app answers through the proxy,
a note round-trips, a backup exists, the volumes exist,
nothing is unhealthy.

The full capstone is in [labs/capstone/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/capstone/README.md).

Next: [Glossary](Glossary)
