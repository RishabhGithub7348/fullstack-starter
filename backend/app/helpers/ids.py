"""
PID generation — ULID-based public ids with a prefix.
Example: usr_01h2xj4qm8k9r5v3... (prefix + ULID, lowercase, <= 40 chars).

Public ids are what you expose in URLs and API responses. The integer primary
key (`id`) never leaves the database.
"""

import random
import time

# Crockford's Base32 (ULID alphabet)
_CROCKFORD_BASE32 = "0123456789abcdefghjkmnpqrstvwxyz"


def _encode_time(timestamp_ms: int, length: int = 10) -> str:
    result = []
    for _ in range(length):
        result.append(_CROCKFORD_BASE32[timestamp_ms & 0x1F])
        timestamp_ms >>= 5
    return "".join(reversed(result))


def _encode_random(length: int = 16) -> str:
    return "".join(random.choice(_CROCKFORD_BASE32) for _ in range(length))


def generate_public_id(prefix: str) -> str:
    """Generate a ULID-based public id with prefix. Format: {prefix}_{ulid}."""
    timestamp_ms = int(time.time() * 1000)
    ulid_str = _encode_time(timestamp_ms) + _encode_random()
    return f"{prefix}_{ulid_str}"
