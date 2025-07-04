psql -U youruser -d sampledb
DROP SCHEMA public CASCADE;
#CREATE SCHEMA public;
DROP DATABASE sampledb;
DROP TABLE sampledb;
CREATE DATABASE sampledb;
\c
rm alembic/versions/*.py
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
