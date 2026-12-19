# Zero-Trust Multi-Cloud Data Migration Engine (Azure to AWS): step-by-step guide

> Follow this document from top to bottom and you will have the whole project running on your own machine, understand every moving part, and know exactly what to change to build your own version. Commands are given for **Windows PowerShell** and for **macOS / Linux (bash)** wherever they differ.

## Contents

1. [What you are building](#what-you-are-building)
2. [Prerequisites](#prerequisites)
3. [Get the code](#get-the-code)
4. [Project map: what every file is for](#project-map-what-every-file-is-for)
5. [Set up your local environment](#set-up-your-local-environment)
6. [Build and understand it, step by step](#build-and-understand-it-step-by-step)
7. [Verify it works](#verify-it-works)
8. [How the CI pipeline protects you](#how-the-ci-pipeline-protects-you)
9. [Make it your own](#make-it-your-own)
10. [Troubleshooting](#troubleshooting)
11. [Clean up](#clean-up)
12. [Further reading](#further-reading)

## What you are building

Plan, transfer and verify a large Azure Blob to S3 migration with short-lived credentials, resumable chunks and SHA-256 manifest reconciliation.

**The problem it solves.** A migrating enterprise must transfer a very large dataset from Azure Blob Storage to S3 over private connectivity, with no long-lived secrets and proof of integrity before decommissioning the source.

![Architecture](architecture.svg)

*Figure 1: the architecture you will assemble. The same diagram, with a written walkthrough of every box and arrow, is in [architecture.md](architecture.md).*

| | |
|---|---|
| Difficulty | Beginner-friendly |
| Time to reproduce | 1 to 2 hours |
| What you need | Git, Python 3.11+ |
| Cloud cost | Nothing. Everything runs locally. |

**How much has been verified.** The unit tests pass (5 tests on the last run). Anything not listed here is a design described in the documentation rather than something measured.

## Prerequisites

Install each tool below, then run its check command. Every check should print a version number rather than an error.

| Tool | Windows (PowerShell) | macOS (Homebrew) | Check |
|---|---|---|---|
| Git | `winget install --id Git.Git -e` | `brew install git` | `git --version` |
| Python 3.12+ | `winget install --id Python.Python.3.12 -e` | `brew install python@3.12` | `python --version` |

On Linux use your package manager (`apt`, `dnf`, ...) or the vendor's download page for the same tools.

## Get the code

```bash
git clone https://github.com/Maarioon/Zero-Trust-Multi-Cloud-Data-Migration-Engine-Azure-to-AWS.git
cd Zero-Trust-Multi-Cloud-Data-Migration-Engine-Azure-to-AWS
```
Look around before you run anything:

```bash
ls            # macOS / Linux
dir           # Windows
```
## Project map: what every file is for

| Path | What it is |
|---|---|
| `.editorconfig` | Editor formatting rules |
| `.github/workflows/ci.yml` | GitHub Actions pipeline (lint, test, validate on every push and pull request) |
| `.gitignore` | Files Git must never track (virtualenvs, state, secrets) |
| `LICENSE` | MIT license |
| `README.md` | Project overview |
| `conftest.py` | pytest configuration so tests can import the project from the repo root |
| `docs/architecture.md` | Documentation |
| `docs/architecture.svg` | Architecture diagram (vector) |
| `migrate/__init__.py` | Package marker |
| `migrate/creds.py` | Refuse to start a job with credentials that will expire mid-transfer. |
| `migrate/plan.py` | Chunk planning and resumability. |
| `migrate/verify.py` | Integrity verification via SHA-256 manifests. |
| `requirements-dev.txt` | Python dependencies |
| `spark/migrate_job.py` | Python module |
| `tests/__init__.py` | Package marker |
| `tests/test_core.py` | Unit tests (5 test functions) |

## Set up your local environment

**Step 1. Create an isolated Python environment** so this project's packages do not mix with anything else on your machine.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell refuses to run the script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and retry.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```
Your prompt now starts with `(.venv)`. Everything you install from here stays inside this folder.

**Step 2. Install the dependencies.**

```bash
pip install -r requirements-dev.txt
```
`requirements-dev.txt` lists exactly what is needed:

```text
pytest>=8
```
**Step 3. Run the tests.** This is the quickest way to prove your environment is correct.

```bash
python -m pytest -v
```
What you should see: every test line ending in `PASSED`, and a final summary like:

```text
5 passed, 1 warning in 0.08s
```
## Build and understand it, step by step

This is the heart of the guide. Each step explains **what** you are building, **why** it is designed that way, and shows the real code from this repository so you can copy the approach for your own project.

### Step 1. Private transit: an IPsec VPN between the AWS VPC and the Azure VNet (or Direct...

**What and why.** Private transit: an IPsec VPN between the AWS VPC and the Azure VNet (or Direct Connect + ExpressRoute); migration workers run in private subnets.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 2. HashiCorp Vault issues short-lived Azure SAS tokens and AWS STS credentials per job;...

**What and why.** HashiCorp Vault issues short-lived Azure SAS tokens and AWS STS credentials per job; the planner refuses tokens whose remaining lifetime is shorter than the job.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 3. The planner splits objects into resumable chunks and records progress, so a restart...

**What and why.** The planner splits objects into resumable chunks and records progress, so a restart continues instead of starting over.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 4. Verification compares SHA-256 manifests from source and destination; decommissioning...

**What and why.** Verification compares SHA-256 manifests from source and destination; decommissioning is allowed only when every object matches.

**Status of this step.** This repository documents the step as part of the design, but does not ship a separate source file for it. To build it yourself: write the smallest module or script that does exactly this one job, give it a unit test in `tests/` that fails first, then connect it to the neighbouring steps using the data shapes shown in the surrounding code.

### Step 5. Supporting files that wire the pieces together

**What and why.** Supporting files that wire the pieces together

**Files for this step:** `migrate/creds.py`, `migrate/plan.py`, `migrate/verify.py`, `spark/migrate_job.py`

`migrate/creds.py` explained: Refuse to start a job with credentials that will expire mid-transfer.

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `usable` | def | `(expires_at: float, now: float, estimated_job_s: float, safety_s: float=600) -> bool` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `usable` (line 5)
  - **Takes** `expires_at` (`float`), `now` (`float`), `estimated_job_s` (`float`), `safety_s` (`float`)
  - **Returns** `expires_at - now >= estimated_job_s + safety_s`

<details>
<summary><code>migrate/creds.py</code> (6 lines) &mdash; click to read the full file</summary>

```python
"""Refuse to start a job with credentials that will expire mid-transfer."""
from __future__ import annotations


def usable(expires_at: float, now: float, estimated_job_s: float, safety_s: float = 600) -> bool:
    return expires_at - now >= estimated_job_s + safety_s
```

</details>

`migrate/plan.py` explained: Chunk planning and resumability.

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `plan` | def | `(objects: dict[str, int], chunk_bytes: int=64 * 1024 * 1024) -> list[tuple[str, int, int]]` | see source |
| `remaining` | def | `(chunks: list[tuple[str, int, int]], completed: set[tuple[str, int]]) -> list[tuple[str, int, int]]` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `plan` (line 5)
  - **Takes** `objects` (`dict[str, int]`), `chunk_bytes` (`int`)
  - **Decides on** `off < size or (size == 0 and off == 0)`; `size == 0`
  - **Returns** `chunks`
- `remaining` (line 18)
  - **Takes** `chunks` (`list[tuple[str, int, int]]`), `completed` (`set[tuple[str, int]]`)
  - **Returns** `[c for c in chunks if (c[0], c[1]) not in completed]`

<details>
<summary><code>migrate/plan.py</code> (19 lines) &mdash; click to read the full file</summary>

```python
"""Chunk planning and resumability."""
from __future__ import annotations


def plan(objects: dict[str, int], chunk_bytes: int = 64 * 1024 * 1024) -> list[tuple[str, int, int]]:
    chunks = []
    for name in sorted(objects):
        size = objects[name]
        off = 0
        while off < size or (size == 0 and off == 0):
            chunks.append((name, off, min(chunk_bytes, size - off)))
            off += chunk_bytes
            if size == 0:
                break
    return chunks


def remaining(chunks: list[tuple[str, int, int]], completed: set[tuple[str, int]]) -> list[tuple[str, int, int]]:
    return [c for c in chunks if (c[0], c[1]) not in completed]
```

</details>

`migrate/verify.py` explained: Integrity verification via SHA-256 manifests.

| Name | Kind | Signature | Notes |
|---|---|---|---|
| `sha256_stream` | def | `(chunks) -> str` | see source |
| `reconcile` | def | `(source: dict[str, str], dest: dict[str, str]) -> dict` | see source |

**Reading guide.** Read the code in this order; each entry says what the function takes, what it decides, what it calls and what it gives back, so you can follow the logic before reading the lines.

- `sha256_stream` (line 7)
  - **Takes** `chunks`
  - **Calls** `sha256`, `hexdigest`, `update`
  - **Returns** `h.hexdigest()`
- `reconcile` (line 14)
  - **Takes** `source` (`dict[str, str]`), `dest` (`dict[str, str]`)
  - **Returns** `{'missing': missing, 'extra': extra, 'corrupt': corrupt, 'safe_to_deco`

<details>
<summary><code>migrate/verify.py</code> (18 lines) &mdash; click to read the full file</summary>

```python
"""Integrity verification via SHA-256 manifests."""
from __future__ import annotations

import hashlib


def sha256_stream(chunks) -> str:
    h = hashlib.sha256()
    for c in chunks:
        h.update(c)
    return h.hexdigest()


def reconcile(source: dict[str, str], dest: dict[str, str]) -> dict:
    missing = sorted(source.keys() - dest.keys())
    extra = sorted(dest.keys() - source.keys())
    corrupt = sorted(k for k in source.keys() & dest.keys() if source[k] != dest[k])
    return {"missing": missing, "extra": extra, "corrupt": corrupt, "safe_to_decommission": not (missing or corrupt)}
```

</details>

<details>
<summary><code>spark/migrate_job.py</code> (11 lines) &mdash; click to read the full file</summary>

```python
from pyspark.sql import SparkSession

# Credentials are injected by Vault-issued, short-lived leases (environment variables / Hadoop credential provider);
# nothing secret is stored in this file.
spark = SparkSession.builder.appName("MultiCloudMigration").getOrCreate()

src = spark.read.parquet("wasbs://container@account.blob.core.windows.net/data/")

(src.write.option("encryption", "aws:kms")
    .mode("overwrite")
    .parquet("s3a://migrated-enterprise-data/"))
```

</details>

**Checkpoint 5.** Run `python -m pytest -v` again; the tests that exercise these files must still pass. If a test fails, the failure message names the exact function and the expected value.

## Verify it works

The tests are the executable specification of the behaviour. Run them all, then one file or one test while you work:

```bash
python -m pytest -v
python -m pytest tests/ -k <word-in-test-name> -v
```
| Test file | Test | What it proves |
|---|---|---|
| `tests/test_core.py` | `test_chunking_covers_every_byte_exactly_once` | Chunking covers every byte exactly once. |
| `tests/test_core.py` | `test_resume_skips_completed_chunks` | Resume skips completed chunks. |
| `tests/test_core.py` | `test_reconcile_reports_each_problem_and_blocks_decommission` | Reconcile reports each problem and blocks decommission. |
| `tests/test_core.py` | `test_streaming_hash_matches_hashlib` | Streaming hash matches hashlib. |
| `tests/test_core.py` | `test_credential_gate` | Credential gate. |

To see that a test genuinely protects behaviour, break the code on purpose (for example change a threshold constant), run the tests, watch the matching test fail with a clear message, then undo the change.

**Further checks suggested by the project:**

- `pytest` covers chunking, resume, manifest comparison with missing/extra/corrupt objects, hashing and the credential gate.

## How the CI pipeline protects you

`.github/workflows/ci.yml` runs automatically on every push and pull request on GitHub, so nobody can merge code that breaks the checks. Its steps, in order:


Open the **Actions** tab of your fork to watch it run. A red cross means a step failed; click it to read the log, fix the cause locally with the same command, and push again.

<details>
<summary><code>.github/workflows/ci.yml</code> (18 lines) &mdash; click to read the full file</summary>

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -r requirements-dev.txt
      - run: python -m pytest -q
```

</details>

## Make it your own

Follow this checklist to turn the project into your own, not a copy of mine:

1. **Fork or copy.** Click *Fork* on GitHub (or `git clone` then delete `.git` and run `git init`) so history starts clean.
2. **Rename identifiers.** Search for the project's resource and package names and replace them with yours: `git grep -n "<old-name>"`.
3. **Swap the inputs.** Replace sample data and config values with your own sources, keeping the data shapes the tests expect.
4. **Change one behaviour at a time.** Write or edit a test first, watch it fail, change the code until it passes.
5. **Keep the tests green.** They are your safety net when you change thresholds, schemas or rules.
6. **Update the diagram** in `docs/architecture.svg` and the notes in `docs/architecture.md` whenever the design changes, so the documentation stays true.
7. **Never commit secrets or account IDs.** Use environment variables or a secret manager; `.gitignore` already excludes common secret files.

### Design decisions you should understand before changing anything

| Challenge | Approach |
|---|---|
| Long-lived keys | Vault leases with TTL checks; nothing is stored in code or config |
| Interrupted transfers | Chunk ledger makes the copy resumable |
| Silent corruption | Hash compare for every object; mismatches are listed by name and block decommissioning |

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `python` is not recognized | Python not on PATH | Reinstall and tick *Add python.exe to PATH*; or use `py` on Windows |
| `ModuleNotFoundError` when running tests | Virtual environment not active or dependencies not installed | Activate `.venv`, then re-run the install command |
| PowerShell: *running scripts is disabled* | Execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `pytest` collects 0 tests | Wrong directory | Run it from the repository root, where `conftest.py` lives |
| Spark job fails at startup | Missing connector JAR or Java | Install JDK 17 and pass the matching `--packages` for your Spark version |

## Clean up

Leave the Python environment with `deactivate` and delete the `.venv` folder when you no longer need it.

## Further reading

- [Spark Structured Streaming guide](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html)
- [pytest documentation](https://docs.pytest.org/)
- [AWS documentation](https://docs.aws.amazon.com/)
- [GitHub Actions documentation](https://docs.github.com/actions)

- Architecture write-up for this repo: [architecture.md](architecture.md)

