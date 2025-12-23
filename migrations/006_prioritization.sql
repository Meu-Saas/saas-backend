-- Migration: Prioritization Matrix (Matriz de Priorizacao)
-- Creates tables for ABC classification and criteria-based scoring

-- Prioritization criteria (configurable by org)
CREATE TABLE IF NOT EXISTS prioritization_criteria (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    weight DECIMAL(5,2) NOT NULL DEFAULT 0,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_prioritization_criteria_org ON prioritization_criteria(org_id);

-- ABC thresholds (configurable by org)
CREATE TABLE IF NOT EXISTS abc_thresholds (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    category VARCHAR(10) NOT NULL,
    min_score DECIMAL(5,2) NOT NULL,
    max_score DECIMAL(5,2) NOT NULL,
    color VARCHAR(20) DEFAULT '#808080',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(org_id, category)
);

CREATE INDEX IF NOT EXISTS idx_abc_thresholds_org ON abc_thresholds(org_id);

-- Account prioritization scores (per account, per criteria)
CREATE TABLE IF NOT EXISTS account_prioritization_scores (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    criteria_id INTEGER NOT NULL REFERENCES prioritization_criteria(id) ON DELETE CASCADE,
    score INTEGER NOT NULL CHECK (score >= 0 AND score <= 5),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(account_id, criteria_id)
);

CREATE INDEX IF NOT EXISTS idx_account_prioritization_scores_account ON account_prioritization_scores(account_id);
CREATE INDEX IF NOT EXISTS idx_account_prioritization_scores_criteria ON account_prioritization_scores(criteria_id);

-- Add prioritization_score column to accounts if not exists
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'accounts' AND column_name = 'prioritization_score'
    ) THEN
        ALTER TABLE accounts ADD COLUMN prioritization_score DECIMAL(5,2) DEFAULT 0;
    END IF;
END $$;

-- Insert default criteria for existing organizations
INSERT INTO prioritization_criteria (org_id, name, description, weight, sort_order)
SELECT 
    o.id,
    c.name,
    c.description,
    c.weight,
    c.sort_order
FROM organizations o
CROSS JOIN (
    VALUES 
        ('Potencial de Receita', 'Potencial de receita anual da conta', 25.00, 1),
        ('Alinhamento Estrategico', 'Alinhamento com a estrategia da empresa', 20.00, 2),
        ('Complexidade de Relacionamento', 'Nivel de complexidade do relacionamento', 15.00, 3),
        ('Engajamento Atual', 'Nivel de engajamento atual da conta', 15.00, 4),
        ('Oportunidade de Expansao', 'Potencial de expansao de negocios', 15.00, 5),
        ('Patrocinio Executivo', 'Nivel de patrocinio executivo', 10.00, 6)
) AS c(name, description, weight, sort_order)
WHERE NOT EXISTS (
    SELECT 1 FROM prioritization_criteria pc WHERE pc.org_id = o.id
);

-- Insert default ABC thresholds for existing organizations
INSERT INTO abc_thresholds (org_id, category, min_score, max_score, color)
SELECT 
    o.id,
    t.category,
    t.min_score,
    t.max_score,
    t.color
FROM organizations o
CROSS JOIN (
    VALUES 
        ('A', 70.00, 100.00, '#22C55E'),
        ('B', 40.00, 69.99, '#EAB308'),
        ('C', 0.00, 39.99, '#EF4444')
) AS t(category, min_score, max_score, color)
WHERE NOT EXISTS (
    SELECT 1 FROM abc_thresholds at WHERE at.org_id = o.id
);
