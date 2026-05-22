from __future__ import annotations

import re
from pathlib import Path

from .rules import city_aliases


def find_city_bio_dirs(bio_root: Path, province: str, city: str) -> list[Path]:
    province_dir = bio_root / province
    dirs: list[Path] = []
    for alias in city_aliases(city):
        path = province_dir / alias
        if path.exists() and path.is_dir() and path not in dirs:
            dirs.append(path)
    return dirs


def find_bio_file(bio_root: Path, province: str, city: str, name: str) -> tuple[Path | None, list[Path]]:
    dirs = find_city_bio_dirs(bio_root, province, city)
    candidates: list[Path] = []
    for directory in dirs:
        candidates.extend(sorted(directory.glob(f"{name}_*_bio.txt")))
        candidates.extend(sorted(directory.glob(f"{name}*bio.txt")))
    seen: list[Path] = []
    for path in candidates:
        if path not in seen:
            seen.append(path)
    if not seen:
        return None, dirs
    seen.sort(key=lambda p: (-p.stat().st_size, len(p.name)))
    return seen[0], dirs


def clean_bio_text(text: str) -> str:
    lines = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def numbered_bio(text: str) -> list[dict[str, str | int]]:
    clean = clean_bio_text(text)
    rows = []
    for idx, line in enumerate(clean.splitlines(), 1):
        prefix = f"L{idx:02d}:"
        if re.match(r"^L\d+[:：]", line):
            rows.append({"line_no": idx, "text": line})
        else:
            rows.append({"line_no": idx, "text": f"{prefix} {line}"})
    return rows


def numbered_bio_text(text: str) -> str:
    return "\n".join(str(row["text"]) for row in numbered_bio(text))

