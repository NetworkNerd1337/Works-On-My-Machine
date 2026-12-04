# Lab 01 — Your first container

Run a container, look inside it, and learn the lesson this whole
series is named after: an image that "works on my machine" only
works because of the environment it was always run with.

## What you will do

1. Run the notes app image with no environment — and watch it fail.
2. Read the failure in the logs and fix it the right way.
3. Run it properly, with a throwaway database, on a port you choose.
4. Exec into a running container, read its logs, stop it, remove it.

## Steps

### 1. Build the image

```bash
docker build -t notes-app app/
```

This builds the same image Compose builds for the stack. It is a
Python image with the notes app and its dependencies baked in —
and nothing else. No database, no configuration.

### 2. Run it with no environment — and watch it fail

```bash
docker run --rm -p 127.0.0.1:8000:8000 notes-app
```

Expected: the container exits almost immediately. Nothing answers
on port 8000. This is the "works on my machine" moment: the image
runs fine for its author, because the author always passes the
environment variable. Run it again and read the logs:

```bash
docker run --name lab01-fail notes-app
docker logs lab01-fail
docker rm lab01-fail
```

Expected in the logs:

```
ERROR: DATABASE_URL is not set.
The notes app needs a Postgres database. Set DATABASE_URL like:
  postgresql://notes:notes-secret@postgres:5432/notes
This image does not ship a database.
```

A container that fails fast with a clear message is a gift. The
alternative — a container that starts, serves 500s, and makes you
guess — is how afternoons disappear.

### 3. Give it a database

The app needs Postgres. Start a throwaway one on its own network:

```bash
docker network create lab01
docker run -d --name lab01-db --network lab01 \
  -e POSTGRES_USER=notes -e POSTGRES_PASSWORD=notes-secret \
  -e POSTGRES_DB=notes postgres:18.7
```

Wait for Postgres to accept connections:

```bash
docker exec lab01-db pg_isready -U notes -d notes
```

Expected: `accepting connections`. Now run the app on the same
network, with the variable set:

```bash
docker run -d --name lab01-app --network lab01 \
  -p 127.0.0.1:8000:8000 \
  -e DATABASE_URL=postgresql://notes:notes-secret@lab01-db:5432/notes \
  notes-app
```

Prove it answers:

```bash
curl http://127.0.0.1:8000/health
```

Expected: `{"status": "ok", "version": "1.0.0"}`. Add a note:

```bash
curl -X POST http://127.0.0.1:8000/api/notes \
  -H 'Content-Type: application/json' \
  -d '{"body": "first note from lab 01"}'
```

### 4. Look inside a running container

```bash
docker ps
docker exec lab01-app ps aux
docker exec lab01-app env | grep -i database
docker logs lab01-app --tail 20
```

`docker exec` runs a command in a container that is already
running. It is how you inspect a live service without stopping
it — and how you confirm what environment a container actually
has, instead of guessing.

### 5. Stop it, remove it, clean up

```bash
docker stop lab01-app lab01-db
docker rm lab01-app lab01-db
docker network rm lab01
docker images | grep notes-app
```

`docker stop` sends SIGTERM and waits (10 seconds by default)
before SIGKILL. `docker rm` deletes the stopped container. The
image stays until you `docker rmi` it — images and containers
are different things, and removing a container never removes
its image.

## What just happened

- A **container** is a running process with its own filesystem,
  network, and environment. It is not a virtual machine: it shares
  your kernel and it is gone when it exits.
- An **image** is the frozen template a container starts from.
  `docker build` makes one; `docker run` starts a container from
  one. Deleting the container does not delete the image.
- **Environment variables are configuration, not code.** The same
  image behaves differently with different variables — that is a
  feature, and it is also the entire "works on my machine" problem.
  The fix is never "it works for me"; the fix is making the
  required environment explicit, the way this image's entrypoint
  does by refusing to start without `DATABASE_URL`.
- **Containers on the same network reach each other by name.**
  The app connects to `lab01-db`, not an IP address — Docker's
  internal DNS resolves container names on a user-created network.

## Troubleshooting

- `docker: Error response from daemon: driver failed programming
  external connectivity` — port 8000 is already in use on your
  laptop. Pick another host port: `-p 127.0.0.1:8001:8000`.
- `curl: (7) Failed to connect` right after `docker run -d` —
  the app is still waiting for Postgres (up to 60 seconds on a
  slow machine). Wait and retry.
- `password authentication failed` — the `DATABASE_URL` password
  does not match the `POSTGRES_PASSWORD` you gave the database.
  Both must agree.
- `could not translate host name "lab01-db"` — the app container
  is not on the `lab01` network. Both containers must share a
  network for name resolution to work.

## Check your work

- [ ] `docker build -t notes-app app/` succeeds
- [ ] Running the image with no `DATABASE_URL` exits with the clear error in the logs
- [ ] `docker exec lab01-db pg_isready` reports `accepting connections`
- [ ] `curl http://127.0.0.1:8000/health` returns `{"status": "ok"}`
- [ ] You created a note through the API and can list it back
- [ ] `docker exec` shows the app's processes and environment
- [ ] `docker stop` + `docker rm` + `docker network rm` leave no lab01 containers behind
