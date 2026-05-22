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
    entries = [RosterEntry(**x) for x in read_json(paths.step_results("step0_prepare", province, city) / "step0_entries.json", [])]
    if args.limit:
        entries = entries[: args.limit]
    llm1, llm2 = run_llm_outputs(
        paths, province, city, entries, "step2", "step2_classify_location", "city_step2_classify.md",
        "llm1_step2_classification.json", "llm2_step2_classification.json", skip_llm=args.skip_llm, force=args.force,
    )
    judge_and_review(
        paths, province, city, entries, "step2", "step2_classify_location", llm1, llm2,
        "diff_step2_classification.json", "step2_disagreement_review.csv", "judge_step2_episode_classification.json",
    )
    print(f"Step2 complete: {province}/{city}, officials={len(entries)}")


if __name__ == "__main__":
    main()

