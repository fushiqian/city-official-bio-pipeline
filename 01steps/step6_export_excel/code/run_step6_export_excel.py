from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03common"))

from city_pipeline_common.export import build_final_rows
from city_pipeline_common.io import ensure_dir, read_csv, read_json, write_csv, write_excel
from city_pipeline_common.paths import ProjectPaths
from city_pipeline_common.rules import FINAL_COLUMNS, normalize_city, normalize_province


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--province", required=True)
    parser.add_argument("--city", required=True)
    parser.add_argument("--promote-final", action="store_true", help="Also copy outputs to 06final_output/{province}/{city}.")
    args = parser.parse_args()
    paths = ProjectPaths.discover(ROOT)
    province, city = normalize_province(args.province), normalize_city(args.city)

    roster_rows = read_csv(paths.step_results("step0_prepare", province, city) / "step0_person_year_roster.csv")
    step1 = read_json(paths.step_results("step1_episode_extract", province, city) / "judge_step1_episodes.json", {})
    step2 = read_json(paths.step_results("step2_classify_location", province, city) / "judge_step2_episode_classification.json", {})
    step3 = read_json(paths.step_results("step3_rank", province, city) / "judge_step3_ranks.json", {})
    step4 = read_json(paths.step_results("step4_person_labels", province, city) / "judge_step4_person_labels.json", {})
    step5 = read_json(paths.step_results("step5_career_labels", province, city) / "judge_step5_career_labels.json", {})

    rows = build_final_rows(roster_rows, step1, step2, step3, step4, step5)
    out_dir = paths.step_results("step6_export_excel", province, city)
    csv_path = out_dir / "final_officials_episode_long.csv"
    xlsx_path = out_dir / "final_officials_episode_long.xlsx"
    write_csv(csv_path, rows, FINAL_COLUMNS)
    write_excel(xlsx_path, rows, FINAL_COLUMNS)

    if args.promote_final:
        final_dir = ensure_dir(paths.final_output / province / city)
        shutil.copy2(csv_path, final_dir / csv_path.name)
        shutil.copy2(xlsx_path, final_dir / xlsx_path.name)
    print(f"Step6 complete: rows={len(rows)}, csv={csv_path}, xlsx={xlsx_path}")


if __name__ == "__main__":
    main()
