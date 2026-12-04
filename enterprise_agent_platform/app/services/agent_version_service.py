import hashlib
import json
from typing import Any


def calculate_config_hash(
    config: dict[str, Any],
) -> str:
    canonical_config = json.dumps(
        config,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        canonical_config.encode("utf-8")
    ).hexdigest()