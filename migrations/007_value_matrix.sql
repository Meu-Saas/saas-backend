-- Migration: Value Matrix (Matriz de Valor)
-- Creates tables for value attributes and stakeholder-attribute relationships

-- Value zones (configurable by org)
CREATE TABLE IF NOT EXISTS value_zones (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(20) DEFAULT '#808080',
    min_importance INTEGER NOT NULL DEFAULT 1,
    min_performance INTEGER NOT NULL DEFAULT 1,
    max_performance INTEGER NOT NULL DEFAULT 5,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_value_zones_org ON value_zones(org_id);

-- Value attributes (per account)
CREATE TABLE IF NOT EXISTS value_attributes (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    importance INTEGER NOT NULL CHECK (importance >= 1 AND importance <= 5),
    performance INTEGER NOT NULL CHECK (performance >= 1 AND performance <= 5),
    recommended_action TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_value_attributes_account ON value_attributes(account_id);

-- Stakeholder-Value Attribute relationships
CREATE TABLE IF NOT EXISTS stakeholder_value_attributes (
    id SERIAL PRIMARY KEY,
    stakeholder_id INTEGER NOT NULL REFERENCES kam_stakeholders(id) ON DELETE CASCADE,
    attribute_id INTEGER NOT NULL REFERENCES value_attributes(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(stakeholder_id, attribute_id)
);

CREATE INDEX IF NOT EXISTS idx_stakeholder_value_attributes_stakeholder ON stakeholder_value_attributes(stakeholder_id);
CREATE INDEX IF NOT EXISTS idx_stakeholder_value_attributes_attribute ON stakeholder_value_attributes(attribute_id);

-- Insert default value zones for existing organizations
INSERT INTO value_zones (org_id, name, color, min_importance, min_performance, max_performance, sort_order)
SELECT 
    o.id,
    z.name,
    z.color,
    z.min_importance,
    z.min_performance,
    z.max_performance,
    z.sort_order
FROM organizations o
CROSS JOIN (
    VALUES 
        ('Imbativel', '#22C55E', 4, 4, 5, 1),
        ('Competitivo', '#3B82F6', 3, 3, 4, 2),
        ('Vulneravel', '#EF4444', 4, 1, 2, 3),
        ('Irrelevante', '#9CA3AF', 1, 1, 5, 4)
) AS z(name, color, min_importance, min_performance, max_performance, sort_order)
WHERE NOT EXISTS (
    SELECT 1 FROM value_zones vz WHERE vz.org_id = o.id
);
