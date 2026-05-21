# BizSuite Docker Deployment

This stack is intended for NAS/server deployment with SQLite as the default
database. It runs Django, the API, and the built Vue frontend on one container
and one port.

Python runtime dependencies are installed from the repository root
`requirements.txt`. The local development environment still uses `pixi.toml` and
`pixi.lock`.

## Quick Start

```bash
git clone <repo-url> biz-suite
cd biz-suite
cp packaging/docker/.env.example .env
docker compose up -d --build
```

For production, change at least `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`,
`DJANGO_CORS_ALLOWED_ORIGINS`, and the `BIZSUITE_TRAEFIK_*` values in `.env`.

Open:

```text
http://<host>:8000/
```

## Dockge / Traefik Layout

For Dockge, clone this repository directly under your Dockge stacks directory:

```text
stacks/
└── biz-suite/
    ├── compose.yaml
    ├── .env
    ├── backend/
    ├── frontend/
    ├── packaging/
    └── data/
```

Then start the root `compose.yaml` from Dockge or the command line:

```bash
cp packaging/docker/.env.example .env
docker compose up -d --build
```

Traefik labels read host, certificate resolver, and Homepage metadata from
`.env`. Do not commit environment-specific domains or secrets.

## Data

The SQLite database and uploaded files are persisted under:

```text
./data
```

Container paths:

```text
/app/data/app.sqlite3
/app/data/backups
/app/data/media
```

## Backup

```bash
docker compose exec bizsuite python backend/manage.py backup_database
```

## Full SQLite Restore

Stop the container before replacing the SQLite file:

```bash
docker compose down
cp data/backups/app_YYYYMMDD_HHMMSS.sqlite3 data/app.sqlite3
docker compose up -d
```
