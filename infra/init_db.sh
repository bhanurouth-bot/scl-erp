#!/bin/bash
set -e

# Create separate databases for each service
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE DATABASE auth_db;
    CREATE DATABASE student_db;
    CREATE DATABASE academic_db;
    CREATE DATABASE finance_db;
    CREATE DATABASE exam_db;
EOSQL