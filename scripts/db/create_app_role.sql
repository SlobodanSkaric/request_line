-- Pravi (ili azurira) aplikativnu rolu koja ima pristup SAMO jednoj bazi.
-- Pokrece se kao admin (pgadmin), jednom po okruzenju.
--
-- Lozinka se cita iz promenljive okruzenja APP_PASSWORD (ne ide u argv ni u git):
--   export APP_PASSWORD="$(python -c 'import secrets; print(secrets.token_urlsafe(18))')"
--   psql "host=<server>.postgres.database.azure.com dbname=postgres user=pgadmin sslmode=require" \
--        -v ON_ERROR_STOP=1 -v app_role=app_dev -v app_db=requestline_dev \
--        -f scripts/db/create_app_role.sql

\getenv app_password APP_PASSWORD

-- Rola (idempotentno): kreiraj ako ne postoji, u svakom slucaju postavi lozinku.
SELECT format('CREATE ROLE %I LOGIN', :'app_role')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'app_role') \gexec
SELECT format('ALTER ROLE %I PASSWORD %L', :'app_role', :'app_password') \gexec

-- Samo ova rola sme da se poveze na svoju bazu.
SELECT format('REVOKE ALL ON DATABASE %I FROM PUBLIC', :'app_db') \gexec
SELECT format('GRANT CONNECT ON DATABASE %I TO %I', :'app_db', :'app_role') \gexec

-- Alembic mora da pravi tabele u public semi.
\connect :"app_db"
SELECT format('GRANT USAGE, CREATE ON SCHEMA public TO %I', :'app_role') \gexec
