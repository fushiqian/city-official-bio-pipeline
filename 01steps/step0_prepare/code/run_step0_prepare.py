from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
import sys
sys.path.insert(0, str(ROOT / "03common"))

from city_pipeline_common.bio import find_bio_file
from city_pipeline_common.io import write_csv, write_json
from city_pipeline_common.paths import ProjectPaths
from city_pipeline_common.roster import expand_person_year, parse_roster
from city_pipeline_common.rules import normalize_city, normalize_province


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--province", required=True)
    parser.add_argument("--city", required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    paths = ProjectPaths.discover(ROOT)
    province = normalize_province(args.province)
    city = normalize_city(args.city)
    roster_path = paths.raw_official_lists / province / f"{city.replace('市', '')}.txt"
    if not roster_path.exists():
        roster_path = paths.raw_official_lists / province / f"{city}.txt"
    entries = parse_roster(roster_path, province=province, city=city)
    if args.limit:
        entries = entries[: args.limit]

    audit_rows = []
    missing_rows = []
    for entry in entries:
        bio_path, dirs = find_bio_file(paths.raw_biographies, province, city, entry.name)
        row = {
            "省份": entry.province,
            "城市": entry.city,
            "姓名": entry.name,
            "名单职务": entry.role,
            "名单起始时间": entry.start,
            "名单终止时间": entry.end,
            "bio_found": 1 if bio_path else 0,
            "bio_path": str(bio_path) if bio_path else "",
            "bio_dirs_checked": ";".join(str(d) for d in dirs),
        }
        audit_rows.append(row)
        if not bio_path:
            missing_rows.append(row)

    result_dir = paths.step_results("step0_prepare", province, city)
    write_csv(result_dir / "step0_input_audit.csv", audit_rows)
    write_csv(result_dir / "step0_missing_bios.csv", missing_rows)
    roster_rows = expand_person_year(entries)
    write_csv(result_dir / "step0_person_year_roster.csv", roster_rows)
    write_json(result_dir / "step0_entries.json", [e.asdict() for e in entries])
    print(f"Step0 complete: {province}/{city}, officials={len(entries)}, missing={len(missing_rows)}, person-years={len(roster_rows)}")


if __name__ == "__main__":
    main()

