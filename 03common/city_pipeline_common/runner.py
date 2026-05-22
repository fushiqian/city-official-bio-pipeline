from __future__ import annotations

import argparse
import sys
from pathlib import Path


def bootstrap_common(current_file: str) -> Path:
    root = Path(current_file).resolve()
    for parent in [root.parent, *root.parents]:
        common = parent / "03common"
        if common.exists():
            sys.path.insert(0, str(common))
            return parent
    raise RuntimeError("Cannot find project root with 03common")


def add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--province", required=True)
    parser.add_argument("--city", required=True)
    parser.add_argument("--limit", type=int, default=0, help="Limit officials for smoke tests.")
    parser.add_argument("--force", action="store_true", help="Overwrite cached outputs.")

