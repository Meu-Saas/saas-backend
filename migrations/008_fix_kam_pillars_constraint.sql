-- Migration: Fix missing unique constraint on kam_pillars table
-- This migration adds the unique constraint that was missing due to CREATE TABLE IF NOT EXISTS

-- Add unique constraint if it doesn't exist
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'kam_pillars_org_id_name_key'
    ) THEN
        ALTER TABLE kam_pillars ADD CONSTRAINT kam_pillars_org_id_name_key UNIQUE (org_id, name);
    END IF;
END $$;
