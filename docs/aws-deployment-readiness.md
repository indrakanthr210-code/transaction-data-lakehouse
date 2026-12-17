# AWS deployment readiness

Status: cloud deployment blocked; local prototype remains available.

On 2026-12-17, AWS authentication and S3 inventory access were verified. A temporary private S3 bucket creation request was denied by an organization-level service control policy. No bucket or compute resource was provisioned by the attempt. No cloud ETL execution is claimed.

## Planned validation
1. Confirm authorized access to a dedicated private S3 bucket and eligible services.
2. Upload synthetic input to a raw prefix.
3. Run the Glue reference transformation on a small sample, with explicit resource limits and no recurring schedule.
4. Validate curated output and reconcile accepted/rejected counts and monetary totals.
5. Capture sanitized execution evidence and remove temporary resources.

Do not upgrade the account or weaken security controls to run this demonstration. Keep credentials, account identifiers and billing details out of the repository.

See [cloud design](cloud-design.md) and [local project](../README.md).
