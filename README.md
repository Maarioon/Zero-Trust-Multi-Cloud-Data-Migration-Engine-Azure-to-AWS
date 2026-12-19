# Zero-Trust Multi-Cloud Data Migration Engine (Azure to AWS)

> **New here? Start with the [step-by-step guide](docs/STEP-BY-STEP.md)** and the **[hands-on walkthrough](docs/WALKTHROUGH.md).** The guide walks through prerequisites, setup, building each component, deploying, verifying, troubleshooting and adapting the project to your own.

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

Full detail, with Windows and macOS/Linux commands, expected output and troubleshooting, is in the [step-by-step guide](docs/STEP-BY-STEP.md). The short version:

1. Install Git and Python 3.11+ (add Docker Desktop and Terraform if the guide's prerequisites list them).
2. Clone and enter the repo: `git clone https://github.com/Maarioon/Zero-Trust-Multi-Cloud-Data-Migration-Engine-Azure-to-AWS.git` then `cd` into it.
3. Create and activate a virtual environment: `python -m venv .venv` then `.\.venv\Scripts\Activate.ps1` (Windows) or `source .venv/bin/activate` (macOS/Linux).
4. Install and test:

```bash
pip install -r requirements-dev.txt && python -m pytest
```

5. Continue with *Build and understand it, step by step* in the guide to run the stack, deploy and adapt it.

## How to prove it works

- `pytest` covers chunking, resume, manifest comparison with missing/extra/corrupt objects, hashing and the credential gate.

## Layout

Every tracked file and what it is for (the step-by-step guide explains each one in depth):

| Path | What it is |
|---|---|
| `.github/workflows/ci.yml` | GitHub Actions pipeline (lint, test, validate on every push and pull request) |
| `README.md` | Project overview |
| `conftest.py` | pytest configuration so tests can import the project from the repo root |
| `docs/architecture.md` | Documentation |
| `migrate/creds.py` | Refuse to start a job with credentials that will expire mid-transfer. |
| `migrate/plan.py` | Chunk planning and resumability. |
| `migrate/verify.py` | Integrity verification via SHA-256 manifests. |
| `requirements-dev.txt` | Python dependencies |
| `spark/migrate_job.py` | Python module |
| `tests/test_core.py` | Unit tests (5 test functions) |

## License

MIT
