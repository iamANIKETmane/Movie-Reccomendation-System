"""Developer checklist for resetting the SampleDatabase PostgreSQL schema.

Purpose:
    Capture the manual sequence of commands required to blow away and
    recreate the development database when migrations drift.

Usage:
    Review the steps below and execute them manually in your shell. They are
    documented here for convenience; this module is not meant to be executed.

Steps:
    1. Connect to PostgreSQL and drop the existing schema/database as needed.
    2. Prune generated Alembic migration versions.
    3. Autogenerate a fresh migration and upgrade to the latest head.

Recommended command sequence:

        psql -U <db_user> -d sampledb
        DROP SCHEMA public CASCADE;
        CREATE SCHEMA public;
        \q

        rm alembic/versions/*.py
        alembic revision --autogenerate -m "Initial schema"
        alembic upgrade head
"""
