"""
Shared Amazon Bedrock runtime client factory for LearningPath AI.

Every Bedrock call gets explicit connect/read timeouts and a bounded
retry budget so a slow model response fails fast instead of outliving
the API Gateway integration (29 s) or the Lambda timeout.

Well-Architected: REL05-BP05 (set client timeouts), REL05-BP03
(control and limit retry calls).
"""

from __future__ import annotations

from typing import Any

import boto3
from botocore.config import Config

#: Seconds to establish the TCP/TLS connection to Bedrock.
CONNECT_TIMEOUT_S: int = 3

#: Synchronous API path (ai-planner behind API Gateway): one attempt,
#: 20 s read timeout keeps the request under the 29 s integration limit.
SYNC_READ_TIMEOUT_S: int = 20
SYNC_MAX_ATTEMPTS: int = 1

#: Asynchronous path (ai-analyzer, invoked with InvocationType=Event):
#: one retry; 2 x (3 s + 10 s) stays inside the 30 s Lambda timeout.
ASYNC_READ_TIMEOUT_S: int = 10
ASYNC_MAX_ATTEMPTS: int = 2


def bedrock_config(read_timeout: int, max_attempts: int) -> Config:
    """Return a botocore Config with explicit timeouts and standard retries."""
    return Config(
        connect_timeout=CONNECT_TIMEOUT_S,
        read_timeout=read_timeout,
        retries={"mode": "standard", "max_attempts": max_attempts},
    )


def make_bedrock_client(sync: bool) -> Any:
    """Create a bedrock-runtime client for a synchronous or async call path."""
    if sync:
        cfg = bedrock_config(SYNC_READ_TIMEOUT_S, SYNC_MAX_ATTEMPTS)
    else:
        cfg = bedrock_config(ASYNC_READ_TIMEOUT_S, ASYNC_MAX_ATTEMPTS)
    return boto3.client("bedrock-runtime", config=cfg)
