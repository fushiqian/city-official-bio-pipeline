from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03common"))

from city_pipeline_common.io import read_json
from city_pipeline_common.paths import ProjectPaths
from city_pipeline_common.roster import RosterEntry
from city_pipeline_common.rules import normalize_city, normalize_province
from city_pipeline_common.step_runner import judge_and_review, run_llm_outputs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--province", required=True)
    parser.add_argument("--city", required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--skip-llm", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    paths = ProjectPaths.discover(ROOT)
    province, city = normalize_province(args.province), normalize_city(args.city)
    entries_raw = read_json(paths.step_results("step0_prepare", province, city) / "step0_entries.json", [])
    entries = [RosterEntry(**x) for x in entries_raw]
    if args.limit:
        entries = entries[: args.limit]
    llm1, llm2 = run_llm_outputs(
        paths, province, city, entries, "step1", "step1_episode_extract", "city_step1_extraction.md",
        "llm1_step1_episodes.json", "llm2_step1_episodes.json", skip_llm=args.skip_llm, force=args.force,
    )
    judge_and_review(
        paths, province, city, entries, "step1", "step1_episode_extract", llm1, llm2,
        "diff_step1_episodes.json", "step1_disagreement_review.csv", "judge_step1_episodes.json",
    )
    print(f"Step1 complete: {province}/{city}, officials={len(entries)}")


if __name__ == "__main__":
    main()

