"""Refuse to start a job with credentials that will expire mid-transfer."""
from __future__ import annotations


def usable(expires_at: float, now: float, estimated_job_s: float, safety_s: float = 600) -> bool:
    return expires_at - now >= estimated_job_s + safety_s
