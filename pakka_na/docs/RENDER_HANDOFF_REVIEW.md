# Render integration review

## Result

The existing Pakka Na? Django build is compatible with the completed Render setup. No application rewrite or database migration is required before the first deploy.

## Already compatible

- Root `Dockerfile`
- Gunicorn production server
- Binding to `0.0.0.0` and Render's `PORT`
- PostgreSQL through `DATABASE_URL`
- `psycopg` PostgreSQL driver
- Migrations during container startup
- Static collection and WhiteNoise
- `/healthz/` endpoint
- No required AI key
- Rules-mode fallback
- Docker Compose for evaluator-local startup

## Repository choice

### Private GitHub repository

Connect Render's GitHub provider and grant the Render GitHub App access to the selected repository. This allows Render to clone the private code. Auto-deploy can remain off until the demo is stable.

### Public GitHub repository URL

Paste the public repository URL without connecting GitHub. Render supports this route, but it requires manual deploys and cannot read a private repository.

## Existing database

Reuse `pakka-na-db` in Singapore. Do not create another database. The revised `render.yaml` defines only a web service and requires `DATABASE_URL` to be supplied manually.

## Required Render values

| Setting | Value |
| --- | --- |
| Runtime | Docker |
| Region | Singapore |
| Plan | Free |
| Health check | `/healthz/` |
| `DATABASE_URL` | Existing database Internal Database URL |
| `DJANGO_DEBUG` | `0` |
| `AI_MODE` | `rules` |
| `DJANGO_SECRET_KEY` | Generated secret |
| `ALLOWED_HOSTS` | Assigned hostname only |
| `CSRF_TRUSTED_ORIGINS` | Full assigned HTTPS origin |

## First-deploy verification

1. Confirm the service becomes Live and `/healthz/` returns `{"status":"ok"}`.
2. Open the website and confirm the Shambu Jewellers home screen.
3. Create a jewellery repair Pakka.
4. Pause, Review and verify a required field appears as missing.
5. Resume, add the missing detail and Review again.
6. Reopen the record from All Pakkas to prove the database write persisted.
7. Check the live page from a phone before recording the video.

## Known risks

- Free web services sleep after inactivity and need a cold start.
- Free PostgreSQL expires after the current free retention period.
- Browser speech recognition depends on browser and device support.
- A private repository cannot use Render's anonymous public-URL deployment route.
