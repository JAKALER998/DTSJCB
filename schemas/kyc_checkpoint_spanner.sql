CREATE TABLE KycCheckpoints (
  CheckpointId STRING(64) NOT NULL,
  EmailHash STRING(128) NOT NULL,
  CredentialReference STRING(256),
  KycStatus STRING(32) NOT NULL,
  AntiTheftStatus STRING(32) NOT NULL,
  Provider STRING(128),
  CreatedAt TIMESTAMP NOT NULL OPTIONS (allow_commit_timestamp = true),
  UpdatedAt TIMESTAMP NOT NULL OPTIONS (allow_commit_timestamp = true)
) PRIMARY KEY (CheckpointId);
