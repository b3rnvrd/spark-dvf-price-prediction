-- Runs once, on the first start of the PostgreSQL container
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS ref;    -- reference data (communes)
CREATE SCHEMA IF NOT EXISTS mart;   -- anonymous dataset ready for analysis
CREATE SCHEMA IF NOT EXISTS ml;     -- feature vectors for similarity search
