from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path

from .rules import normalize_city, normalize_province


@dataclass
class RosterEntry:
    province: str
    city: str
    name: str
    role: str
    start: str
    end: str

    def asdict(self) -> dict[str, str]:
        return asdict(self)


def parse_year(text: str) -> int | None:
    m = re.search(r"(19|20)\d{2}", str(text or ""))
    return int(m.group(0)) if m else None


def parse_roster(path: Path, province: str | None = None, city: str | None = None) -> list[RosterEntry]:
    text = path.read_text(encoding="utf-8-sig")
    current_role = ""
    file_city = path.stem
    out: list[RosterEntry] = []
    province_value = province or ""
    city_value = city or file_city
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("省份"):
            province_value = normalize_province(line.split("：", 1)[-1].split(":", 1)[-1])
            continue
        if line.startswith("地市"):
            city_value = normalize_city(line.split("：", 1)[-1].split(":", 1)[-1])
            continue
        m_role = re.match(r"^\[(.+?)\]$", line)
        if m_role:
            current_role = m_role.group(1).strip()
            continue
        if "," in line or "，" in line:
            parts = re.split(r"[,，]", line, maxsplit=1)
            name = re.sub(r"[（(].*?[）)]", "", parts[0]).strip()
            period = parts[1].strip() if len(parts) > 1 else ""
            if "-" in period:
                start, end = period.split("-", 1)
            elif "—" in period:
                start, end = period.split("—", 1)
            else:
                start, end = "", ""
            out.append(RosterEntry(
                province=normalize_province(province_value),
                city=normalize_city(city_value),
                name=name,
                role=current_role,
                start=start.strip(),
                end=end.strip(),
            ))
    return out


def expand_person_year(entries: list[RosterEntry], end_year: int = 2026) -> list[dict[str, str | int]]:
    rows: list[dict[str, str | int]] = []
    for entry in entries:
        start_year = parse_year(entry.start)
        end_year_value = end_year if "至今" in entry.end else parse_year(entry.end)
        if start_year is None:
            continue
        if end_year_value is None:
            end_year_value = start_year
        for year in range(start_year, end_year_value + 1):
            rows.append({
                "年份": year,
                "省份": entry.province,
                "城市": entry.city,
                "姓名": entry.name,
                "名单职务": entry.role,
                "名单起始时间": entry.start,
                "名单终止时间": entry.end,
            })
    return rows

