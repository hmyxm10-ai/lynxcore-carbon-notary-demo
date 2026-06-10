import hashlib
import json
from typing import Any


def normalize_for_hash(data: Any) -> str:
    """Return deterministic JSON text for repeatable SHA-256 hashing."""
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def sha256_hash(data: Any) -> str:
    payload = normalize_for_hash(data)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
