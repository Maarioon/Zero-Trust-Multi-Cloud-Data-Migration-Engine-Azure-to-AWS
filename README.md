# Zero-Trust Multi-Cloud Data Migration Engine (Azure to AWS)

Plan, transfer and verify a large Azure Blob to S3 migration with short-lived credentials, resumable chunks and SHA-256 manifest reconciliation.

![Architecture](docs/architecture.svg)

## Problem

A migrating enterprise must transfer a very large dataset from Azure Blob Storage to S3 over private connectivity, with no long-lived secrets and proof of integrity before decommissioning the source.

## Architecture

- Private transit: an IPsec VPN between the AWS VPC and the Azure VNet (or Direct Connect + ExpressRoute); migration workers run in private subnets.
- HashiCorp Vault issues short-lived Azure SAS tokens and AWS STS credentials per job; the planner refuses tokens whose remaining lifetime is shorter than the job.
- The planner splits objects into resumable chunks and records progress, so a restart continues instead of starting over.
- Verification compares SHA-256 manifests from source and destination; decommissioning is allowed only when every object matches.

| Component | Role |
|---|---|
| `migrate/plan.py` | Chunk planning and resume from completed chunks |
| `migrate/verify.py` | Manifest reconciliation and streaming SHA-256 |
| `migrate/creds.py` | Credential lifetime gate |
| `spark/migrate_job.py` | PySpark copy job writing KMS-encrypted Parquet |

## Operational challenges and how this design handles them

| Challenge | Approach |
|---|---|
| Long-lived keys | Vault leases with TTL checks; nothing is stored in code or config |
| Interrupted transfers | Chunk ledger makes the copy resumable |
| Silent corruption | Hash compare for every object; mismatches are listed by name and block decommissioning |

## Getting started

```bash
pip install -r requirements-dev.txt && python -m pytest
```

## How to prove it works

- `pytest` covers chunking, resume, manifest comparison with missing/extra/corrupt objects, hashing and the credential gate.

## Layout

```
src dirs   migrate
other       spark
tests/      unit tests
```

## License

MIT
