# Hands-on walkthrough: move data from Azure to AWS safely, resumably, and prove nothing was lost

Migrating terabytes between clouds fails in boring ways: the temporary credentials expire halfway, one network blip restarts a 10 hour copy, and weeks later someone discovers a few files are corrupt after the source was deleted. This project builds the guardrails as tested Python: refuse to start with credentials that will expire mid-job (`migrate/creds.py`), split work into **resumable chunks** (`migrate/plan.py`), and **prove integrity** with checksums before anything is decommissioned (`migrate/verify.py`), plus a Spark job that does the copy (`spark/migrate_job.py`).

Time: about 60 minutes. Python 3.11+ for the guardrails. The Spark job needs a Spark environment with Azure and AWS connectors, and real Azure and AWS storage.

> "Zero trust" here means: no long-lived keys. Credentials are short-lived leases (for example issued by HashiCorp Vault), and nothing secret lives in the code or the repository.

---

## Step 1. Tests

```powershell
git clone https://github.com/Maarioon/Zero-Trust-Multi-Cloud-Data-Migration-Engine-Azure-to-AWS.git
cd Zero-Trust-Multi-Cloud-Data-Migration-Engine-Azure-to-AWS
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -q
```

## Step 2. Will the credentials outlive the job? (`migrate/creds.py`)

`usable(expires_at, now, estimated_job_s, safety_s=600)` is true only when the remaining lifetime is at least the estimated duration **plus a 10 minute margin**. Real results (times in seconds):

```text
usable(expires 5000, now 0, job 3600)  -> True    5000 >= 3600 + 600
usable(expires 5000, now 0, job 4500)  -> False   needs 5100: refuse and fetch a longer lease
usable(expires 4200, now 0, job 3600)  -> True    4200 >= 4200 exactly (boundary is inclusive)
```

Failing at the start, with a clear reason, is far better than failing at hour 9 with a partial copy.

## Step 3. Plan resumable chunks (`migrate/plan.py`)

`plan(objects, chunk_bytes=64 MiB)` turns `{name: size}` into a sorted list of `(name, offset, length)` chunks; `remaining(chunks, completed)` removes chunks already done, identified by `(name, offset)`. Real run with a 64 MiB file `a.bin`, a file `b.bin` of 64 MiB + 10 bytes, and an empty file:

```text
plan -> [('a.bin', 0, 67108864),
         ('b.bin', 0, 67108864), ('b.bin', 67108864, 10),
         ('empty', 0, 0)]
remaining(plan, completed={('a.bin',0), ('b.bin',0)}) -> [('b.bin', 67108864, 10), ('empty', 0, 0)]
```

Note the **empty file still gets one zero-length chunk**, so it is copied (and verified) rather than silently skipped, and the file ending exactly on a chunk boundary does not produce an extra empty chunk. Persist the `completed` set (a manifest in storage, or a database) after each chunk, and a restart continues instead of starting over.

## Step 4. Prove integrity (`migrate/verify.py`)

`sha256_stream(chunks)` hashes data piece by piece without loading it all (real check: hashing `b"he"` then `b"llo"` equals the SHA-256 of `b"hello"`: True). `reconcile(source, dest)` compares two `{object: checksum}` manifests:

```text
source {a:1, b:2, c:3}  vs  dest {a:1, b:X, d:4}
 -> {'missing': ['c'], 'extra': ['d'], 'corrupt': ['b'], 'safe_to_decommission': False}

source {a:1}  vs  dest {a:1}
 -> {'missing': [], 'extra': [], 'corrupt': [], 'safe_to_decommission': True}
```

Only when `safe_to_decommission` is true do you have evidence to retire the source. "Extra" objects on the destination also block it, deliberately: unexpected data deserves a human look. Build the source manifest **before** copying, from the source, and the destination manifest by reading back from the destination: comparing a checksum with itself proves nothing.

## Step 5. The copy job (`spark/migrate_job.py`)

```python
src = spark.read.parquet("wasbs://container@account.blob.core.windows.net/data/")
(src.write.option("encryption", "aws:kms").mode("overwrite").parquet("s3a://migrated-enterprise-data/"))
```

It reads Parquet from Azure Blob Storage and writes it to S3 (placeholders for container, account and bucket: replace them). Things to understand before using it:

- Credentials come from the environment or Hadoop configuration as short-lived leases; the file has none, which is correct.
- `.option("encryption", "aws:kms")` is a writer option that Spark's Parquet source does not recognise; **real server-side KMS encryption is configured on the S3A connector** (`spark.hadoop.fs.s3a.server-side-encryption-algorithm=SSE-KMS` and `fs.s3a.server-side-encryption.key`) or enforced with a bucket default-encryption setting. Treat the option as documentation of intent and set the real configuration.
- `mode("overwrite")` replaces whatever is at the destination: dangerous for a re-run after a partial failure if the destination holds other data. Prefer writing to a new prefix per run.
- The Spark job does not use the chunk planner: Parquet **directory** copies are handled by Spark partitions. The planner and verifier are for byte-level object copies (`azcopy`, `rclone`, or your own tool) and for the manifest checks around any method.

## Step 6. A sensible overall runbook

1. Inventory the source and build the checksum manifest.
2. Check `usable(...)` for each credential against the estimated duration.
3. Copy with resumability (chunks and a completed manifest).
4. Read back the destination, build its manifest, run `reconcile`.
5. Only on `safe_to_decommission`, keep the source read-only for a cooling period, then retire it.

## Exercises

1. Add a `retry_chunks(failed, max_attempts)` helper and test it.
2. Make `reconcile` also report a size mismatch separately from a checksum mismatch.
3. Save and load the `completed` set as JSON, and test a simulated crash and resume.
4. Add a lint that rejects configs containing keys that look like long-lived credentials.
5. Use S3 Batch Operations or `aws s3 sync` and verify the result with `reconcile`.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `usable` false every time | Lease too short for the job | Request a longer lease or split the job |
| Resume re-copies everything | `completed` not persisted | Write it after each chunk |
| S3 objects unencrypted | The writer option is ignored | Set S3A SSE-KMS config or bucket default encryption |
| Checksums differ but sizes match | Silent corruption, or a changed source | Re-copy those objects; freeze the source |
