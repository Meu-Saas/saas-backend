-- Migration: Fix missing columns from partial migration 004
-- This migration ensures all required columns exist before migration 005 runs

-- Ensure organizations table exists first
CREATE TABLE IF NOT EXISTS organizations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    logo_url VARCHAR(500),
    settings JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create user_role enum if it doesn't exist
DO $$ BEGIN
    CREATE TYPE user_role AS ENUM ('admin', 'kam', 'gestor');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Add org_id to users if missing
ALTER TABLE users ADD COLUMN IF NOT EXISTS org_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS role user_role DEFAULT 'kam';
ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE;

-- Check if kam_pillars exists and add org_id if missing
DO $$
BEGIN
    -- If kam_pillars exists but doesn't have org_id, add it
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'kam_pillars') THEN
        IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'kam_pillars' AND column_name = 'org_id') THEN
            ALTER TABLE kam_pillars ADD COLUMN org_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE;
        END IF;
    ELSE
        -- Create kam_pillars table if it doesn't exist
        CREATE TABLE kam_pillars (
            id SERIAL PRIMARY KEY,
            org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            tactical_description TEXT,
            strategic_description TEXT,
            sort_order INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(org_id, name)
        );
    END IF;
END $$;

-- Create index on kam_pillars org_id if it doesn't exist
CREATE INDEX IF NOT EXISTS idx_kam_pillars_org_id ON kam_pillars(org_id);

-- Ensure accounts table has org_id (it should be recreated in 004, but just in case)
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'accounts') THEN
        IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'accounts' AND column_name = 'org_id') THEN
            ALTER TABLE accounts ADD COLUMN org_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE;
        END IF;
    END IF;
END $$;
