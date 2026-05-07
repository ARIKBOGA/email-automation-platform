-- Email Automation Platform — PostgreSQL Initialization
-- This file is executed once when the database is first created

-- Create required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy matching and duplicate detection
CREATE EXTENSION IF NOT EXISTS "btree_gin";
CREATE EXTENSION IF NOT EXISTS "btree_gist";

-- Set default schema search path
ALTER ROLE "user" SET search_path = public;

-- Enable UUID as default for id columns
CREATE SCHEMA IF NOT EXISTS public;

-- Log statement to verify initialization
DO $$ 
BEGIN
    RAISE NOTICE 'Email Platform database initialized successfully';
END $$;
