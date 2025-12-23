-- Migration: KAM Plan Account-Based Tables
-- This migration creates account-based KAM Plan tables for simpler data management

-- ============================================
-- 1. KAM PILLARS (Account-based, not kam_plan-based)
-- ============================================
-- Drop the old kam_pillars if it exists and recreate with account_id
DROP TABLE IF EXISTS kam_maturity_items CASCADE;

-- Recreate kam_pillars with account_id for account-based storage
ALTER TABLE kam_pillars ADD COLUMN IF NOT EXISTS account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE;
ALTER TABLE kam_pillars ADD COLUMN IF NOT EXISTS current_level VARCHAR(20) DEFAULT 'tactical' CHECK (current_level IN ('tactical', 'transition', 'strategic'));
ALTER TABLE kam_pillars ADD COLUMN IF NOT EXISTS kam_analysis TEXT;
ALTER TABLE kam_pillars ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;

-- Remove unique constraint on org_id, name if it exists (allow same pillar name per account)
-- Use DO block to safely handle case where constraint doesn't exist
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.table_constraints 
               WHERE constraint_name = 'kam_pillars_org_id_name_key' 
               AND table_name = 'kam_pillars') THEN
        ALTER TABLE kam_pillars DROP CONSTRAINT kam_pillars_org_id_name_key;
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_kam_pillars_account_id ON kam_pillars(account_id);

-- ============================================
-- 2. KAM MATURITY ITEMS
-- ============================================
CREATE TABLE IF NOT EXISTS kam_maturity_items (
    id SERIAL PRIMARY KEY,
    pillar_id INTEGER NOT NULL REFERENCES kam_pillars(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    is_checked BOOLEAN DEFAULT FALSE,
    score INTEGER DEFAULT 0 CHECK (score >= 0 AND score <= 5),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_maturity_items_pillar_id ON kam_maturity_items(pillar_id);

-- ============================================
-- 3. KAM DIAGNOSTICS (Account-based)
-- ============================================
CREATE TABLE IF NOT EXISTS kam_diagnostics (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    current_situation TEXT,
    strategic_objectives TEXT,
    main_initiatives TEXT,
    swot_strengths TEXT,
    swot_weaknesses TEXT,
    swot_opportunities TEXT,
    swot_threats TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(account_id)
);

CREATE INDEX IF NOT EXISTS idx_kam_diagnostics_org_id ON kam_diagnostics(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_diagnostics_account_id ON kam_diagnostics(account_id);

-- ============================================
-- 4. KAM PAINS (linked to diagnostics)
-- ============================================
CREATE TABLE IF NOT EXISTS kam_pains (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    diagnostic_id INTEGER NOT NULL REFERENCES kam_diagnostics(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    impact VARCHAR(20) DEFAULT 'medium' CHECK (impact IN ('low', 'medium', 'high')),
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    affected_area VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_pains_org_id ON kam_pains(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_pains_diagnostic_id ON kam_pains(diagnostic_id);

-- ============================================
-- 5. KAM STAKEHOLDERS (Account-based)
-- ============================================
CREATE TABLE IF NOT EXISTS kam_stakeholders (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    contact_id INTEGER REFERENCES contacts(id) ON DELETE SET NULL,
    contact_name VARCHAR(255) NOT NULL,
    role VARCHAR(255),
    area VARCHAR(255),
    power_level INTEGER DEFAULT 1 CHECK (power_level >= 1 AND power_level <= 5),
    support_level VARCHAR(20) DEFAULT 'neutral' CHECK (support_level IN ('supporter', 'neutral', 'opponent')),
    relationship_level VARCHAR(20) DEFAULT 'neutral' CHECK (relationship_level IN ('cold', 'neutral', 'good', 'sponsor')),
    objective TEXT,
    engagement_strategy TEXT,
    show_in_orgchart BOOLEAN DEFAULT TRUE,
    superior_id INTEGER REFERENCES kam_stakeholders(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_stakeholders_org_id ON kam_stakeholders(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_stakeholders_account_id ON kam_stakeholders(account_id);
CREATE INDEX IF NOT EXISTS idx_kam_stakeholders_contact_id ON kam_stakeholders(contact_id);

-- ============================================
-- 6. KAM WALLET SHARE (Account-based, simpler structure)
-- ============================================
DROP TABLE IF EXISTS kam_wallet_share CASCADE;

CREATE TABLE kam_wallet_share (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    business_line VARCHAR(255) NOT NULL,
    annual_potential DECIMAL(15, 2) DEFAULT 0,
    current_revenue DECIMAL(15, 2) DEFAULT 0,
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_wallet_share_org_id ON kam_wallet_share(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_wallet_share_account_id ON kam_wallet_share(account_id);

-- ============================================
-- 7. KAM ACTIONS (Account-based, simpler structure)
-- ============================================
DROP TABLE IF EXISTS kam_actions CASCADE;

CREATE TABLE kam_actions (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    strategic_objective TEXT NOT NULL,
    action TEXT NOT NULL,
    action_type VARCHAR(100),
    main_stakeholder_id INTEGER REFERENCES kam_stakeholders(id) ON DELETE SET NULL,
    responsible VARCHAR(255),
    planned_start_date DATE,
    planned_end_date DATE,
    status VARCHAR(20) DEFAULT 'planned' CHECK (status IN ('planned', 'in_progress', 'completed', 'cancelled')),
    result TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_actions_org_id ON kam_actions(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_actions_account_id ON kam_actions(account_id);
CREATE INDEX IF NOT EXISTS idx_kam_actions_status ON kam_actions(status);

-- ============================================
-- 8. KAM RISKS (Account-based, simpler structure)
-- ============================================
DROP TABLE IF EXISTS kam_risks CASCADE;

CREATE TABLE kam_risks (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    type VARCHAR(50) DEFAULT 'operational' CHECK (type IN ('financial', 'political', 'technical', 'operational')),
    probability INTEGER DEFAULT 1 CHECK (probability >= 1 AND probability <= 5),
    impact INTEGER DEFAULT 1 CHECK (impact >= 1 AND impact <= 5),
    mitigation_plan TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_risks_org_id ON kam_risks(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_risks_account_id ON kam_risks(account_id);

-- ============================================
-- 9. KAM COMPETITORS (Account-based)
-- ============================================
DROP TABLE IF EXISTS kam_competitors CASCADE;

CREATE TABLE kam_competitors (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    area VARCHAR(255),
    perceived_strength INTEGER DEFAULT 1 CHECK (perceived_strength >= 1 AND perceived_strength <= 5),
    strong_points TEXT,
    weak_points TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_competitors_org_id ON kam_competitors(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_competitors_account_id ON kam_competitors(account_id);
