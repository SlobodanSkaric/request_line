-- Creates (or updates) the application role with access to ONLY one database.
-- Run as admin (pgadmin), once per environment.
--
-- Password is read from the APP_PASSWORD environment variable (not argv, not git):
--   export APP_PASSWORD="$(python -c 'import secrets; print(secrets.token_urlsafe(18))')"
--   psql "host=<server>.postgres.database.azure.com dbname=postgres user=pgadmin sslmode=require" \
--        -v ON_ERROR_STOP=1 -v app_role=app_dev -v app_db=requestline_dev \
--        -f scripts/db/create_app_role.sql

\getenv app_password APP_PASSWORD

-- Role (idempotent): create if missing, always set the password.
SELECT format('CREATE ROLE %I LOGIN', :'app_role')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'app_role') \gexec
SELECT format('ALTER ROLE %I PASSWORD %L', :'app_role', :'app_password') \gexec

-- Only this role may connect to its own database.
SELECT format('REVOKE ALL ON DATABASE %I FROM PUBLIC', :'app_db') \gexec
SELECT format('GRANT CONNECT ON DATABASE %I TO %I', :'app_db', :'app_role') \gexec

-- Alembic must be able to create tables in the public schema.
\connect :"app_db"
SELECT format('GRANT USAGE, CREATE ON SCHEMA public TO %I', :'app_role') \gexec
