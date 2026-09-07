from __future__ import annotations
import hashlib, json
from typing import Any

LAYERS = tuple(f"W{i}" for i in range(11))

def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",", ":")).encode()).hexdigest()

def empty_stage_vector() -> dict[str,int]:
    return {k:0 for k in LAYERS}

def normalize_mask(values) -> list[int]:
    out=sorted({int(v) for v in values})
    if any(v<0 or v>=24 for v in out): raise ValueError("24D mask coordinate out of range")
    return out
