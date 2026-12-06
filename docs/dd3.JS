/**
 * THIS # Review-only deployment checklist
 *
 * This checklist is for an authorized deployment of the local PySpark export and
 * tokenized KYC schema templates. It is not an authorization to deploy to
 * third-party systems or to process payments.
 *
 * ## Before deployment
 *
 * - [ ] Confirm the target Google Cloud project and billing account belong to the
 *       deploying organization.
 * - [ ] Confirm the operator has least-privilege IAM roles for the target
 *       BigQuery dataset, Cloud Spanner database, and Spark runtime.
 * - [ ] Confirm the target dataset, table, database, and table names.
 * - [ ] Confirm that only `email_hash` and `credential_reference` are stored.
 * - [ ] Verify that passwords, raw email addresses, payment data, identity
 *       documents, and private keys are absent from code, fixtures, and logs.
 * - [ ] Configure credentials through the platform secret manager or workload
 *       identity; do not commit credentials or place them in command arguments.
 * - [ ] Review retention, deletion, access logging, and incident-response
 *       requirements for KYC-related data.
 *
 * ## Validation
 *
 * - [ ] Run `python3 -m unittest discover -v`.
 * - [ ] Validate `schemas/kyc_checkpoint_bigquery.json` as JSON.
 * - [ ] Review the Spanner DDL in a non-production environment.
 * - [ ] Run the PySpark export against a test output path.
 * - [ ] Inspect generated records for schema, coordinate order, and absence of
 *       sensitive values.
 * - [ ] Confirm the integrity hash verification tests pass.
 *
 * ## Release and rollback
 *
 * - [ ] Obtain human approval for the reviewed commit and target environment.
 * - [ ] Deploy only through the organization’s approved CI/CD or Codespaces
 *       workflow.
 * - [ ] Record the commit SHA, deployment identity, timestamp, and target
 *       environment.
 * - [ ] Monitor job completion, write failures, access denials, and unexpected
 *       data volume.
 * - [ ] If validation or monitoring fails, stop the job and restore the prior
 *       schema or application version using the approved rollback procedure.
 * - [ ] Revoke temporary credentials and close the change record after review.
 */

const DEPLOYMENT_CHECKLIST = Object.freeze({
  title: "Review-only deployment checklist",
  purpose:
    "This checklist is for an authorized deployment of the local PySpark export and tokenized KYC schema templates. It is not an authorization to deploy to third-party systems or to process payments.",
  sections: Object.freeze({
    beforeDeployment: Object.freeze([
      "Confirm the target Google Cloud project and billing account belong to the deploying organization.",
      "Confirm the operator has least-privilege IAM roles for the target BigQuery dataset, Cloud Spanner database, and Spark runtime.",
      "Confirm the target dataset, table, database, and table names.",
      "Confirm that only email_hash and credential_reference are stored.",
      "Verify that passwords, raw email addresses, payment data, identity documents, and private keys are absent from code, fixtures, and logs.",
      "Configure credentials through the platform secret manager or workload identity; do not commit credentials or place them in command arguments.",
      "Review retention, deletion, access logging, and incident-response requirements for KYC-related data."
    ]),
    validation: Object.freeze([
      "Run python3 -m unittest discover -v.",
      "Validate schemas/kyc_checkpoint_bigquery.json as JSON.",
      "Review the Spanner DDL in a non-production environment.",
      "Run the PySpark export against a test output path.",
      "Inspect generated records for schema, coordinate order, and absence of sensitive values.",
      "Confirm the integrity hash verification tests pass."
    ]),
    releaseAndRollback: Object.freeze([
      "Obtain human approval for the reviewed commit and target environment.",
      "Deploy only through the organization’s approved CI/CD or Codespaces workflow.",
      "Record the commit SHA, deployment identity, timestamp, and target environment.",
      "Monitor job completion, write failures, access denials, and unexpected data volume.",
      "If validation or monitoring fails, stop the job and restore the prior schema or application version using the approved rollback procedure.",
      "Revoke temporary credentials and close the change record after review."
    ])
  })
});

export default DEPLOYMENT_CHECKLIST;