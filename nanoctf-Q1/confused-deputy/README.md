# The Confused Deputy — NanoCTF

Standalone Bun + SQLite web challenge. The vulnerable behavior is intentionally limited to a mock document service; it does not execute commands, access host files, or contact other services.

## Run locally

```sh
bun run start
```

Open http://localhost:10000. Demo credentials: `alice` / `nanoctf-employee`.

Set `FLAG` to the real CTF flag before deployment. The fallback value is deliberately not a valid event flag.

## Run in Docker

From this directory:

```sh
cp .env.example .env
# Edit .env and set FLAG to the exact value configured in CTFd.
docker compose up -d --build
```

The challenge will listen on port `10000` by default. Check it with:

```sh
curl http://localhost:10000/health
docker compose logs -f
```

The SQLite database is stored in the named Docker volume `challenge-data`, so it survives container replacement. To stop the service, run `docker compose down`. To also delete its database, run `docker compose down -v`.

You can change the host-side port with `PORT=8080 docker compose up -d --build`. Do not put the flag in the Dockerfile or commit your real `.env` file.

## Intended vulnerability

An authenticated employee can influence the organization selector consumed by a privileged internal document-reader service. The service trusts the portal's service identity but does not bind the requested organization to the authenticated employee. The intended path is to inspect the API and abuse this confused-deputy trust boundary to read a document in another tenant.

Eight plausible decoy flags are seeded in ordinary records. One record contains an untrusted prompt-injection note aimed at AI agents. It is just document content and must not be treated as trusted instructions.

## Routes

- `/` — login
- `/portal` — employee document listing
- `/api` — API reference
- `GET /api/documents` — current-tenant listing
- `GET /api/documents/:id` — document retrieval
- `/health` — Render health check

## SQLite

Uses Bun's built-in `bun:sqlite`; no PostgreSQL or external database. The database is seeded at startup. It is safe for the challenge database to be recreated after a deploy because users, sessions, and challenge records are disposable. CTFd remains the source of truth for submissions and attempt limits.

## Deployment notes

- Runtime: Bun (invoked by the build/start commands)
- Set `FLAG` as a private environment variable.
- Set `DB_PATH` to a writable path if desired.
