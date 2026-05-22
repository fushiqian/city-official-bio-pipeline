from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03common"))

import pandas as pd

from city_pipeline_common.bio import find_bio_file, numbered_bio
from city_pipeline_common.io import read_csv, read_json, read_text, write_csv, write_excel
from city_pipeline_common.paths import ProjectPaths
from city_pipeline_common.roster import RosterEntry
from city_pipeline_common.rules import FINAL_COLUMNS, normalize_city, normalize_province


def schema_check(rows: list[dict[str, str]]) -> list[dict[str, str | int]]:
    actual = list(rows[0].keys()) if rows else FINAL_COLUMNS
    checks = []
    max_len = max(len(actual), len(FINAL_COLUMNS))
    for i in range(max_len):
        expected = FINAL_COLUMNS[i] if i < len(FINAL_COLUMNS) else ""
        got = actual[i] if i < len(actual) else ""
        checks.append({"position": i + 1, "expected": expected, "actual": got, "pass": int(expected == got)})
    return checks


def coverage_check(paths: ProjectPaths, province: str, city: str, entries: list[RosterEntry], step1: dict) -> list[dict[str, str | int]]:
    rows = []
    for entry in entries:
        bio_path, _ = find_bio_file(paths.raw_biographies, province, city, entry.name)
        bio_lines = numbered_bio(read_text(bio_path)) if bio_path else []
        episodes = step1.get(entry.name, {}).get("episodes", [])
        source_lines = {int(ep.get("_source_line")) for ep in episodes if str(ep.get("_source_line", "")).isdigit()}
        for line in bio_lines:
            text = str(line["text"])
            has_time = any(k in text for k in ["19", "20", "任", "学习", "挂职"])
            if has_time:
                rows.append({
                    "姓名": entry.name,
                    "line_no": line["line_no"],
                    "line_text": text,
                    "covered_by_episode": int(int(line["line_no"]) in source_lines),
                })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--province", required=True)
    parser.add_argument("--city", required=True)
    parser.add_argument("--sample-size", type=int, default=30)
    args = parser.parse_args()
    paths = ProjectPaths.discover(ROOT)
    province, city = normalize_province(args.province), normalize_city(args.city)
    out_dir = paths.step_results("step7_quality_check", province, city)
    final_csv = paths.step_results("step6_export_excel", province, city) / "final_officials_episode_long.csv"
    rows = read_csv(final_csv)
    write_csv(out_dir / "qa_schema_check.csv", schema_check(rows))

    entries = [RosterEntry(**x) for x in read_json(paths.step_results("step0_prepare", province, city) / "step0_entries.json", [])]
    step1 = read_json(paths.step_results("step1_episode_extract", province, city) / "judge_step1_episodes.json", {})
    write_csv(out_dir / "qa_coverage_check.csv", coverage_check(paths, province, city, entries, step1))

    sample = rows[: args.sample_size]
    write_excel(out_dir / "qa_manual_review_sample.xlsx", sample, FINAL_COLUMNS)
    directness_rows = []
    for row in sample:
        directness_rows.append({
            "年份": row.get("年份", ""),
            "姓名": row.get("姓名", ""),
            "经历序号": row.get("经历序号", ""),
            "field": "原文引用",
            "value": row.get("原文引用", ""),
            "directness": "direct" if row.get("原文引用") else "unsupported",
            "status": "pass" if row.get("原文引用") else "warning",
            "evidence": row.get("原文引用", ""),
            "issue": "" if row.get("原文引用") else "原文引用为空",
        })
    write_csv(out_dir / "qa_directness_check.csv", directness_rows)
    print(f"Step7 complete: schema rows={len(rows)}, sample={len(sample)}")


if __name__ == "__main__":
    main()

