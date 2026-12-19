import hashlib

from migrate.creds import usable
from migrate.plan import plan, remaining
from migrate.verify import reconcile, sha256_stream

MB = 1024 * 1024


def test_chunking_covers_every_byte_exactly_once():
    objs = {"a": 150 * MB, "b": 10, "c": 0}
    chunks = plan(objs, chunk_bytes=64 * MB)
    for name, size in objs.items():
        parts = [c for c in chunks if c[0] == name]
        assert sum(c[2] for c in parts) == size
        assert [c[1] for c in parts] == sorted(c[1] for c in parts)
    assert len([c for c in chunks if c[0] == "a"]) == 3 and len([c for c in chunks if c[0] == "c"]) == 1


def test_resume_skips_completed_chunks():
    chunks = plan({"a": 150 * MB}, 64 * MB)
    assert remaining(chunks, {("a", 0)}) == chunks[1:]


def test_reconcile_reports_each_problem_and_blocks_decommission():
    r = reconcile({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "X", "z": "9"})
    assert r == {"missing": ["c"], "extra": ["z"], "corrupt": ["b"], "safe_to_decommission": False}
    assert reconcile({"a": "1"}, {"a": "1"})["safe_to_decommission"]


def test_streaming_hash_matches_hashlib():
    assert sha256_stream([b"he", b"llo"]) == hashlib.sha256(b"hello").hexdigest()


def test_credential_gate():
    assert usable(expires_at=10_000, now=0, estimated_job_s=3600)
    assert not usable(expires_at=3600, now=0, estimated_job_s=3600)
