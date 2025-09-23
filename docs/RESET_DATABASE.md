# Resetting the PostgreSQL Schema

Purpose: capture the manual sequence required to drop and recreate the development database schema when migrations drift.

This is documentation only; do not execute this file. Run the commands below manually in your shell.

## Steps

1) Connect to PostgreSQL and drop the schema

```
psql -U <db_user> -d sampledb
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
\q
```

2) Prune migration versions and regenerate

```
rm alembic/versions/*.py
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```
