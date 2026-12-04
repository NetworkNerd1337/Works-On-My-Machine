# Lab 01 — Your First Container

Run a container, look inside it, and learn the lesson this whole
series is named after: an image that "works on my machine" only
works because of the environment it was always run with.

## Steps

1. **Build the image:** `docker build -t notes-app app/`. It is a
   Python image with the notes app baked in — and nothing else.
   No database, no configuration.
2. **Run it with no environment — and watch it fail:**
   `docker run --rm -p 8000:8000 notes-app` exits
   immediately. Read the logs: `ERROR: DATABASE_URL is not set.`
   A container that fails fast with a clear message is a gift.
3. **Give it a database:** start a throwaway Postgres on its own
   network, wait for `pg_isready`, then run the app on the same
   network with `DATABASE_URL` set. `curl` the health endpoint —
   it answers.
4. **Look inside a running container:** `docker exec` for
   processes and environment, `docker logs` for what it said.
5. **Stop it, remove it, clean up:** `docker stop`, `docker rm`,
   `docker network rm`. Removing a container never removes its
   image.

## The lesson

- A **container** is a running process with its own filesystem,
  network, and environment. It is gone when it exits.
- An **image** is the frozen template a container starts from.
- **Environment variables are configuration, not code.** The
  same image behaves differently with different variables — that
  is a feature, and it is also the entire "works on my machine"
  problem. The fix is making the required environment explicit,
  the way this image's entrypoint does by refusing to start
  without `DATABASE_URL`.
- **Containers on the same network reach each other by name.**
  The app connects to the database container by name, not by IP.

The full lab is in [labs/01-first-container/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/01-first-container/README.md).

Next: [Lab 02 — Compose](Lab-02-Compose)
