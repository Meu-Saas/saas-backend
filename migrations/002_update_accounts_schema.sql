
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS description TEXT;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS kam_stage VARCHAR(50);

UPDATE accounts SET kam_stage = lifecycle_stage WHERE kam_stage IS NULL;

ALTER TABLE accounts DROP COLUMN IF EXISTS lifecycle_stage;
ALTER TABLE accounts DROP COLUMN IF EXISTS revenue;
ALTER TABLE accounts DROP COLUMN IF EXISTS contact_name;
ALTER TABLE accounts DROP COLUMN IF EXISTS contact_email;
ALTER TABLE accounts DROP COLUMN IF EXISTS contact_phone;
ALTER TABLE accounts DROP COLUMN IF EXISTS notes;

ALTER TABLE accounts ALTER COLUMN kam_stage SET NOT NULL;
ALTER TABLE accounts ADD CONSTRAINT accounts_kam_stage_check 
    CHECK (kam_stage IN ('discovery', 'development', 'expansion', 'retention'));

DROP INDEX IF EXISTS idx_accounts_lifecycle_stage;
CREATE INDEX IF NOT EXISTS idx_accounts_kam_stage ON accounts(kam_stage);
