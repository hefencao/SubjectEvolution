from __future__ import annotations

import argparse
import json
from pathlib import Path

from studies.knowledge_epistemic_readback_natural_structural_supply_v1.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    audit_panel,
    canonical_sha256,
    verify_target,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--panel', choices=tuple(PANEL_SEEDS), required=True)
    args = parser.parse_args()
    verify_target(target=args.target)
    RESULT_ROOT.mkdir(parents=True, exist_ok=False)
    payload = audit_panel(args.panel)
    payload['canonical_sha256'] = canonical_sha256(payload)
    out = RESULT_ROOT / f"{args.panel}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
