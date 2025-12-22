-- Migration: Multi-tenant KAM CRM Restructure
-- This migration creates the complete multi-tenant schema for the KAM CRM system

-- ============================================
-- 1. ORGANIZATIONS (Tenants)
-- ============================================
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

CREATE INDEX IF NOT EXISTS idx_organizations_slug ON organizations(slug);

-- ============================================
-- 2. USER ROLES ENUM
-- ============================================
DO $$ BEGIN
    CREATE TYPE user_role AS ENUM ('admin', 'kam', 'gestor');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- ============================================
-- 3. USERS (Updated for multi-tenant)
-- ============================================
-- Add new columns to existing users table
ALTER TABLE users ADD COLUMN IF NOT EXISTS org_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS role user_role DEFAULT 'kam';
ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_url VARCHAR(500);
ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR(50);

CREATE INDEX IF NOT EXISTS idx_users_org_id ON users(org_id);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- ============================================
-- 4. CONFIGURATION TABLES (Admin configurable)
-- ============================================

-- 4.1 Account Categories (A/B/C, Estratégica, etc.)
CREATE TABLE IF NOT EXISTS account_categories (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_account_categories_org_id ON account_categories(org_id);

-- 4.2 Pipeline Stages (Funil de vendas)
CREATE TABLE IF NOT EXISTS pipeline_stages (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',
    probability INTEGER DEFAULT 0 CHECK (probability >= 0 AND probability <= 100),
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_pipeline_stages_org_id ON pipeline_stages(org_id);

-- 4.3 Value Zones (Imbatível, Competitivo, Vulnerável, etc.)
CREATE TABLE IF NOT EXISTS value_zones (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',
    description TEXT,
    min_importance INTEGER DEFAULT 1,
    max_importance INTEGER DEFAULT 5,
    min_performance INTEGER DEFAULT 1,
    max_performance INTEGER DEFAULT 5,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_value_zones_org_id ON value_zones(org_id);

-- 4.4 KAM Pillars (Anatomia KAM)
CREATE TABLE IF NOT EXISTS kam_pillars (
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

CREATE INDEX IF NOT EXISTS idx_kam_pillars_org_id ON kam_pillars(org_id);

-- 4.5 Prioritization Criteria (Matriz de Priorização)
CREATE TABLE IF NOT EXISTS prioritization_criteria (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    weight DECIMAL(5,2) DEFAULT 1.0 CHECK (weight >= 0 AND weight <= 100),
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_prioritization_criteria_org_id ON prioritization_criteria(org_id);

-- 4.6 ABC Thresholds (Faixas de classificação)
CREATE TABLE IF NOT EXISTS abc_thresholds (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    category VARCHAR(10) NOT NULL,
    min_score DECIMAL(5,2) NOT NULL,
    max_score DECIMAL(5,2) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, category)
);

CREATE INDEX IF NOT EXISTS idx_abc_thresholds_org_id ON abc_thresholds(org_id);

-- 4.7 Activity Types
CREATE TABLE IF NOT EXISTS activity_types (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    icon VARCHAR(50),
    color VARCHAR(7) DEFAULT '#6B7280',
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_activity_types_org_id ON activity_types(org_id);

-- 4.8 KAM Action Types
CREATE TABLE IF NOT EXISTS kam_action_types (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, name)
);

CREATE INDEX IF NOT EXISTS idx_kam_action_types_org_id ON kam_action_types(org_id);

-- ============================================
-- 5. ACCOUNTS (Updated for multi-tenant)
-- ============================================
-- Drop old accounts table and recreate with proper structure
DROP TABLE IF EXISTS accounts CASCADE;

CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    cnpj VARCHAR(20),
    website VARCHAR(255),
    segment VARCHAR(100),
    region VARCHAR(100),
    city VARCHAR(100),
    state VARCHAR(50),
    estimated_revenue DECIMAL(15, 2),
    employee_count INTEGER,
    category_id INTEGER REFERENCES account_categories(id) ON DELETE SET NULL,
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'at_risk', 'lost', 'inactive')),
    is_strategic BOOLEAN DEFAULT FALSE,
    notes TEXT,
    prioritization_score DECIMAL(5,2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_accounts_org_id ON accounts(org_id);
CREATE INDEX IF NOT EXISTS idx_accounts_user_id ON accounts(user_id);
CREATE INDEX IF NOT EXISTS idx_accounts_category_id ON accounts(category_id);
CREATE INDEX IF NOT EXISTS idx_accounts_status ON accounts(status);
CREATE INDEX IF NOT EXISTS idx_accounts_is_strategic ON accounts(is_strategic);

-- ============================================
-- 6. CONTACTS
-- ============================================
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(100),
    department VARCHAR(100),
    email VARCHAR(255),
    phone VARCHAR(50),
    mobile VARCHAR(50),
    linkedin_url VARCHAR(500),
    is_key_stakeholder BOOLEAN DEFAULT FALSE,
    power_level INTEGER CHECK (power_level >= 1 AND power_level <= 5),
    support_level VARCHAR(20) CHECK (support_level IN ('supporter', 'neutral', 'opponent')),
    relationship_level VARCHAR(20) CHECK (relationship_level IN ('cold', 'neutral', 'good', 'sponsor')),
    manager_id INTEGER REFERENCES contacts(id) ON DELETE SET NULL,
    show_in_orgchart BOOLEAN DEFAULT TRUE,
    engagement_objective TEXT,
    engagement_strategy TEXT,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_contacts_org_id ON contacts(org_id);
CREATE INDEX IF NOT EXISTS idx_contacts_account_id ON contacts(account_id);
CREATE INDEX IF NOT EXISTS idx_contacts_user_id ON contacts(user_id);
CREATE INDEX IF NOT EXISTS idx_contacts_manager_id ON contacts(manager_id);

-- ============================================
-- 7. OPPORTUNITIES (Updated)
-- ============================================
DROP TABLE IF EXISTS opportunities CASCADE;

CREATE TABLE opportunities (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    value DECIMAL(15, 2),
    stage_id INTEGER REFERENCES pipeline_stages(id) ON DELETE SET NULL,
    probability INTEGER DEFAULT 0 CHECK (probability >= 0 AND probability <= 100),
    expected_close_date DATE,
    origin VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_opportunities_org_id ON opportunities(org_id);
CREATE INDEX IF NOT EXISTS idx_opportunities_account_id ON opportunities(account_id);
CREATE INDEX IF NOT EXISTS idx_opportunities_user_id ON opportunities(user_id);
CREATE INDEX IF NOT EXISTS idx_opportunities_stage_id ON opportunities(stage_id);

-- Opportunity stage history for reporting
CREATE TABLE IF NOT EXISTS opportunity_stage_history (
    id SERIAL PRIMARY KEY,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    from_stage_id INTEGER REFERENCES pipeline_stages(id) ON DELETE SET NULL,
    to_stage_id INTEGER REFERENCES pipeline_stages(id) ON DELETE SET NULL,
    changed_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_opp_stage_history_opportunity_id ON opportunity_stage_history(opportunity_id);

-- Opportunity stakeholders (many-to-many with contacts)
CREATE TABLE IF NOT EXISTS opportunity_stakeholders (
    id SERIAL PRIMARY KEY,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    contact_id INTEGER NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    role_in_deal VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(opportunity_id, contact_id)
);

-- ============================================
-- 8. ACTIVITIES
-- ============================================
CREATE TABLE IF NOT EXISTS activities (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE,
    opportunity_id INTEGER REFERENCES opportunities(id) ON DELETE CASCADE,
    contact_id INTEGER REFERENCES contacts(id) ON DELETE CASCADE,
    type_id INTEGER REFERENCES activity_types(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    scheduled_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'cancelled', 'rescheduled')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_activities_org_id ON activities(org_id);
CREATE INDEX IF NOT EXISTS idx_activities_user_id ON activities(user_id);
CREATE INDEX IF NOT EXISTS idx_activities_account_id ON activities(account_id);
CREATE INDEX IF NOT EXISTS idx_activities_opportunity_id ON activities(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_activities_status ON activities(status);
CREATE INDEX IF NOT EXISTS idx_activities_scheduled_at ON activities(scheduled_at);

-- ============================================
-- 9. KAM PLAN
-- ============================================
CREATE TABLE IF NOT EXISTS kam_plans (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    year INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'completed', 'archived')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(account_id, year)
);

CREATE INDEX IF NOT EXISTS idx_kam_plans_org_id ON kam_plans(org_id);
CREATE INDEX IF NOT EXISTS idx_kam_plans_account_id ON kam_plans(account_id);

-- 9.1 KAM Diagnosis (Diagnóstico & Contexto)
CREATE TABLE IF NOT EXISTS kam_diagnosis (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    current_situation TEXT,
    strategic_objectives TEXT,
    ongoing_initiatives TEXT,
    strengths TEXT,
    weaknesses TEXT,
    opportunities TEXT,
    threats TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(kam_plan_id)
);

-- 9.2 Pain Points (Dores)
CREATE TABLE IF NOT EXISTS kam_pain_points (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    impact VARCHAR(20) CHECK (impact IN ('low', 'medium', 'high')),
    priority VARCHAR(20) CHECK (priority IN ('low', 'medium', 'high')),
    affected_area VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_pain_points_plan_id ON kam_pain_points(kam_plan_id);

-- 9.3 KAM Pillar Assessments (Anatomia)
CREATE TABLE IF NOT EXISTS kam_pillar_assessments (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    pillar_id INTEGER NOT NULL REFERENCES kam_pillars(id) ON DELETE CASCADE,
    maturity_level VARCHAR(20) CHECK (maturity_level IN ('tactical', 'transitioning', 'strategic')),
    analysis TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(kam_plan_id, pillar_id)
);

-- 9.4 Pillar Checklist Items
CREATE TABLE IF NOT EXISTS kam_pillar_checklist_items (
    id SERIAL PRIMARY KEY,
    pillar_id INTEGER NOT NULL REFERENCES kam_pillars(id) ON DELETE CASCADE,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pillar_checklist_pillar_id ON kam_pillar_checklist_items(pillar_id);

-- 9.5 Pillar Checklist Responses
CREATE TABLE IF NOT EXISTS kam_pillar_checklist_responses (
    id SERIAL PRIMARY KEY,
    assessment_id INTEGER NOT NULL REFERENCES kam_pillar_assessments(id) ON DELETE CASCADE,
    checklist_item_id INTEGER NOT NULL REFERENCES kam_pillar_checklist_items(id) ON DELETE CASCADE,
    is_checked BOOLEAN DEFAULT FALSE,
    score INTEGER CHECK (score >= 1 AND score <= 5),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(assessment_id, checklist_item_id)
);

-- 9.6 Wallet Share (Potencial x Participação)
CREATE TABLE IF NOT EXISTS kam_wallet_share (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    business_line VARCHAR(255) NOT NULL,
    annual_potential DECIMAL(15, 2),
    current_revenue DECIMAL(15, 2),
    share_percentage DECIMAL(5, 2) GENERATED ALWAYS AS (
        CASE WHEN annual_potential > 0 THEN (current_revenue / annual_potential) * 100 ELSE 0 END
    ) STORED,
    gap DECIMAL(15, 2) GENERATED ALWAYS AS (annual_potential - current_revenue) STORED,
    priority VARCHAR(20) CHECK (priority IN ('low', 'medium', 'high')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_wallet_share_plan_id ON kam_wallet_share(kam_plan_id);

-- 9.7 KAM Actions (Plano de Ação)
CREATE TABLE IF NOT EXISTS kam_actions (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    strategic_objective TEXT,
    action_description TEXT NOT NULL,
    action_type_id INTEGER REFERENCES kam_action_types(id) ON DELETE SET NULL,
    stakeholder_id INTEGER REFERENCES contacts(id) ON DELETE SET NULL,
    responsible_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    planned_start_date DATE,
    planned_end_date DATE,
    actual_end_date DATE,
    status VARCHAR(20) DEFAULT 'planned' CHECK (status IN ('planned', 'in_progress', 'completed', 'cancelled')),
    result TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_actions_plan_id ON kam_actions(kam_plan_id);
CREATE INDEX IF NOT EXISTS idx_kam_actions_status ON kam_actions(status);

-- 9.8 Risks
CREATE TABLE IF NOT EXISTS kam_risks (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    risk_type VARCHAR(50) CHECK (risk_type IN ('financial', 'political', 'technical', 'operational', 'other')),
    probability INTEGER CHECK (probability >= 1 AND probability <= 5),
    impact INTEGER CHECK (impact >= 1 AND impact <= 5),
    exposure INTEGER GENERATED ALWAYS AS (probability * impact) STORED,
    mitigation_plan TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_risks_plan_id ON kam_risks(kam_plan_id);

-- 9.9 Competitors
CREATE TABLE IF NOT EXISTS kam_competitors (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    area VARCHAR(255),
    perceived_strength INTEGER CHECK (perceived_strength >= 1 AND perceived_strength <= 5),
    strengths TEXT,
    weaknesses TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_kam_competitors_plan_id ON kam_competitors(kam_plan_id);

-- ============================================
-- 10. VALUE MATRIX
-- ============================================
CREATE TABLE IF NOT EXISTS value_attributes (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    importance INTEGER CHECK (importance >= 1 AND importance <= 5),
    performance INTEGER CHECK (performance >= 1 AND performance <= 5),
    gap INTEGER GENERATED ALWAYS AS (importance - performance) STORED,
    zone_id INTEGER REFERENCES value_zones(id) ON DELETE SET NULL,
    recommended_action TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_value_attributes_account_id ON value_attributes(account_id);

-- ============================================
-- 11. PRIORITIZATION SCORES
-- ============================================
CREATE TABLE IF NOT EXISTS account_prioritization_scores (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    criteria_id INTEGER NOT NULL REFERENCES prioritization_criteria(id) ON DELETE CASCADE,
    score INTEGER CHECK (score >= 1 AND score <= 5),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(account_id, criteria_id)
);

CREATE INDEX IF NOT EXISTS idx_prioritization_scores_account_id ON account_prioritization_scores(account_id);

-- ============================================
-- 12. QUARTERLY ENGAGEMENT PLANS
-- ============================================
CREATE TABLE IF NOT EXISTS quarterly_engagement_plans (
    id SERIAL PRIMARY KEY,
    kam_plan_id INTEGER NOT NULL REFERENCES kam_plans(id) ON DELETE CASCADE,
    quarter INTEGER CHECK (quarter >= 1 AND quarter <= 4),
    year INTEGER NOT NULL,
    stakeholder_id INTEGER REFERENCES contacts(id) ON DELETE CASCADE,
    relationship_objective TEXT,
    interaction_type VARCHAR(100),
    frequency VARCHAR(50) CHECK (frequency IN ('weekly', 'biweekly', 'monthly', 'quarterly', 'ad_hoc')),
    responsible_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    status VARCHAR(20) DEFAULT 'planned' CHECK (status IN ('planned', 'completed', 'overdue')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_quarterly_plans_kam_plan_id ON quarterly_engagement_plans(kam_plan_id);

-- ============================================
-- 13. MEETINGS (Updated)
-- ============================================
DROP TABLE IF EXISTS meetings CASCADE;

CREATE TABLE meetings (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE SET NULL,
    activity_id INTEGER REFERENCES activities(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    meeting_date TIMESTAMP WITH TIME ZONE NOT NULL,
    transcript_text TEXT,
    audio_filename VARCHAR(255),
    executive_summary TEXT,
    context TEXT,
    pain_points TEXT,
    opportunities TEXT,
    suggested_solutions TEXT,
    next_steps TEXT,
    email_suggestion TEXT,
    analysis_status VARCHAR(50) DEFAULT 'pending' CHECK (analysis_status IN ('pending', 'processing', 'completed', 'failed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_meetings_org_id ON meetings(org_id);
CREATE INDEX IF NOT EXISTS idx_meetings_user_id ON meetings(user_id);
CREATE INDEX IF NOT EXISTS idx_meetings_account_id ON meetings(account_id);
CREATE INDEX IF NOT EXISTS idx_meetings_meeting_date ON meetings(meeting_date);

-- ============================================
-- 14. DOCUMENTS
-- ============================================
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    file_url VARCHAR(500) NOT NULL,
    file_type VARCHAR(50),
    file_size INTEGER,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_documents_org_id ON documents(org_id);
CREATE INDEX IF NOT EXISTS idx_documents_account_id ON documents(account_id);

-- ============================================
-- 15. INTERACTION HISTORY
-- ============================================
CREATE TABLE IF NOT EXISTS interaction_history (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE,
    contact_id INTEGER REFERENCES contacts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    interaction_type VARCHAR(50) NOT NULL,
    description TEXT,
    interaction_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_interaction_history_org_id ON interaction_history(org_id);
CREATE INDEX IF NOT EXISTS idx_interaction_history_account_id ON interaction_history(account_id);
CREATE INDEX IF NOT EXISTS idx_interaction_history_contact_id ON interaction_history(contact_id);

-- ============================================
-- 16. CUSTOM FIELDS (for future extensibility)
-- ============================================
CREATE TABLE IF NOT EXISTS custom_field_definitions (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('account', 'contact', 'opportunity', 'activity')),
    field_name VARCHAR(100) NOT NULL,
    field_type VARCHAR(50) NOT NULL CHECK (field_type IN ('text', 'number', 'date', 'select', 'multiselect', 'boolean')),
    options JSONB,
    is_required BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, entity_type, field_name)
);

CREATE TABLE IF NOT EXISTS custom_field_values (
    id SERIAL PRIMARY KEY,
    field_id INTEGER NOT NULL REFERENCES custom_field_definitions(id) ON DELETE CASCADE,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER NOT NULL,
    value_text TEXT,
    value_number DECIMAL(15, 4),
    value_date DATE,
    value_boolean BOOLEAN,
    value_json JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(field_id, entity_type, entity_id)
);

CREATE INDEX IF NOT EXISTS idx_custom_field_values_entity ON custom_field_values(entity_type, entity_id);

-- ============================================
-- 17. NOTIFICATIONS
-- ============================================
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    message TEXT,
    link VARCHAR(500),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read);

-- ============================================
-- 18. AUDIT LOG
-- ============================================
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    org_id INTEGER REFERENCES organizations(id) ON DELETE SET NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER NOT NULL,
    action VARCHAR(20) NOT NULL CHECK (action IN ('create', 'update', 'delete')),
    old_values JSONB,
    new_values JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_log_org_id ON audit_log(org_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_entity ON audit_log(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_created_at ON audit_log(created_at);

-- ============================================
-- 19. UPDATE TRIGGERS
-- ============================================
DROP TRIGGER IF EXISTS update_organizations_updated_at ON organizations;
CREATE TRIGGER update_organizations_updated_at BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_contacts_updated_at ON contacts;
CREATE TRIGGER update_contacts_updated_at BEFORE UPDATE ON contacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_activities_updated_at ON activities;
CREATE TRIGGER update_activities_updated_at BEFORE UPDATE ON activities
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_kam_plans_updated_at ON kam_plans;
CREATE TRIGGER update_kam_plans_updated_at BEFORE UPDATE ON kam_plans
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_kam_diagnosis_updated_at ON kam_diagnosis;
CREATE TRIGGER update_kam_diagnosis_updated_at BEFORE UPDATE ON kam_diagnosis
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_kam_actions_updated_at ON kam_actions;
CREATE TRIGGER update_kam_actions_updated_at BEFORE UPDATE ON kam_actions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_value_attributes_updated_at ON value_attributes;
CREATE TRIGGER update_value_attributes_updated_at BEFORE UPDATE ON value_attributes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_meetings_updated_at ON meetings;
CREATE TRIGGER update_meetings_updated_at BEFORE UPDATE ON meetings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 20. DEFAULT DATA SEEDING FUNCTION
-- ============================================
CREATE OR REPLACE FUNCTION seed_organization_defaults(org_id_param INTEGER)
RETURNS VOID AS $$
BEGIN
    -- Default Account Categories
    INSERT INTO account_categories (org_id, name, color, sort_order) VALUES
        (org_id_param, 'A', '#22C55E', 1),
        (org_id_param, 'B', '#EAB308', 2),
        (org_id_param, 'C', '#EF4444', 3),
        (org_id_param, 'Estratégica', '#8B5CF6', 4)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default Pipeline Stages
    INSERT INTO pipeline_stages (org_id, name, color, probability, sort_order) VALUES
        (org_id_param, 'Lead', '#6B7280', 10, 1),
        (org_id_param, 'Qualificado', '#3B82F6', 25, 2),
        (org_id_param, 'Proposta', '#F59E0B', 50, 3),
        (org_id_param, 'Negociação', '#8B5CF6', 75, 4),
        (org_id_param, 'Ganho', '#22C55E', 100, 5),
        (org_id_param, 'Perdido', '#EF4444', 0, 6)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default Value Zones
    INSERT INTO value_zones (org_id, name, color, min_importance, max_importance, min_performance, max_performance, sort_order) VALUES
        (org_id_param, 'Imbatível', '#22C55E', 4, 5, 4, 5, 1),
        (org_id_param, 'Competitivo', '#3B82F6', 3, 5, 3, 4, 2),
        (org_id_param, 'Vulnerável', '#EF4444', 4, 5, 1, 2, 3),
        (org_id_param, 'Irrelevante', '#6B7280', 1, 2, 1, 5, 4)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default KAM Pillars
    INSERT INTO kam_pillars (org_id, name, description, tactical_description, strategic_description, sort_order) VALUES
        (org_id_param, 'Estratégia', 'Alinhamento estratégico com o cliente', 'Foco em transações individuais', 'Parceria estratégica de longo prazo', 1),
        (org_id_param, 'Criação de Valor', 'Geração de valor para o cliente', 'Venda de produtos/serviços', 'Co-criação de soluções', 2),
        (org_id_param, 'Relacionamento Executivo', 'Relacionamento com C-level', 'Contato operacional', 'Acesso executivo', 3),
        (org_id_param, 'Governança', 'Estrutura de governança da conta', 'Gestão reativa', 'Governança estruturada', 4),
        (org_id_param, 'Entregas', 'Qualidade das entregas', 'Entregas básicas', 'Excelência operacional', 5),
        (org_id_param, 'KPIs', 'Indicadores de performance', 'Métricas básicas', 'KPIs estratégicos compartilhados', 6)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default Prioritization Criteria
    INSERT INTO prioritization_criteria (org_id, name, description, weight, sort_order) VALUES
        (org_id_param, 'Potencial de Receita', 'Potencial de faturamento com a conta', 25, 1),
        (org_id_param, 'Alinhamento Estratégico', 'Alinhamento com estratégia da empresa', 20, 2),
        (org_id_param, 'Complexidade de Relacionamento', 'Nível de complexidade do relacionamento', 15, 3),
        (org_id_param, 'Engajamento Atual', 'Nível de engajamento atual', 15, 4),
        (org_id_param, 'Oportunidade de Expansão', 'Potencial de expansão', 15, 5),
        (org_id_param, 'Patrocínio Executivo', 'Nível de patrocínio executivo', 10, 6)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default ABC Thresholds
    INSERT INTO abc_thresholds (org_id, category, min_score, max_score, color) VALUES
        (org_id_param, 'A', 80, 100, '#22C55E'),
        (org_id_param, 'B', 50, 79.99, '#EAB308'),
        (org_id_param, 'C', 0, 49.99, '#EF4444')
    ON CONFLICT (org_id, category) DO NOTHING;

    -- Default Activity Types
    INSERT INTO activity_types (org_id, name, icon, color, sort_order) VALUES
        (org_id_param, 'Ligação', 'phone', '#3B82F6', 1),
        (org_id_param, 'Reunião', 'calendar', '#8B5CF6', 2),
        (org_id_param, 'E-mail', 'mail', '#F59E0B', 3),
        (org_id_param, 'Tarefa', 'check-square', '#6B7280', 4),
        (org_id_param, 'Visita', 'map-pin', '#22C55E', 5)
    ON CONFLICT (org_id, name) DO NOTHING;

    -- Default KAM Action Types
    INSERT INTO kam_action_types (org_id, name, description, sort_order) VALUES
        (org_id_param, 'Reunião C-Level', 'Reunião com executivos', 1),
        (org_id_param, 'POC', 'Prova de conceito', 2),
        (org_id_param, 'Workshop', 'Workshop técnico ou de negócios', 3),
        (org_id_param, 'QBR', 'Quarterly Business Review', 4),
        (org_id_param, 'Apresentação', 'Apresentação de solução', 5),
        (org_id_param, 'Negociação', 'Negociação comercial', 6)
    ON CONFLICT (org_id, name) DO NOTHING;
END;
$$ LANGUAGE plpgsql;
