from __future__ import annotations

from pathlib import Path
from typing import Any

from .bio import find_bio_file, numbered_bio_text
from .io import read_csv, read_json, read_text, write_csv, write_json
from .llm import LLMConfig, chat_json, default_llm_configs
from .paths import ProjectPaths
from .roster import RosterEntry
from .validation import REVIEW_COLUMNS, apply_manual_decisions, auto_judge, build_review_rows, diff_records, merge_existing_manual_decisions


STEP_FIELDS = {
    "step1": ["起始时间", "终止时间", "供职单位", "职务", "原文引用"],
    "step2": ["组织标签", "标志位", "任职地（省）", "任职地（市）", "中央/地方", "该条是市长", "该条是书记"],
    "step3": ["该条行政级别", "争议未解决"],
    "step4": ["出生年份", "籍贯", "籍贯（市）", "少数民族", "女性", "全日制本科", "本省学习", "本市学习", "是否落马", "落马原因", "备注栏"],
    "step5": ["升迁_市长", "升迁_书记", "本省提拔", "本市提拔", "是否当过市长", "是否当过书记"],
}


def prompt_text(paths: ProjectPaths, step_dir: str, prompt_file: str) -> str:
    return read_text(paths.step_prompt(step_dir, prompt_file))


def make_step_input(paths: ProjectPaths, province: str, city: str, entry: RosterEntry, step: str) -> str:
    bio_path, _ = find_bio_file(paths.raw_biographies, province, city, entry.name)
    bio_text = numbered_bio_text(read_text(bio_path)) if bio_path else ""
    step0_dir = paths.step_results("step0_prepare", province, city)
    if step == "step1":
        return f"BEGIN TARGET\nprovince: {province}\ncity: {city}\nname: {entry.name}\nEND TARGET\n\nBEGIN BIOGRAPHY TEXT\n{bio_text}\nEND BIOGRAPHY TEXT"
    step1 = read_json(paths.step_results("step1_episode_extract", province, city) / "judge_step1_episodes.json", {})
    if step == "step2":
        return f"BEGIN TARGET\nprovince: {province}\ncity: {city}\nname: {entry.name}\nEND TARGET\n\nBEGIN EPISODES\n{step1.get(entry.name, {})}\nEND EPISODES"
    step2 = read_json(paths.step_results("step2_classify_location", province, city) / "judge_step2_episode_classification.json", {})
    if step == "step3":
        return f"BEGIN TARGET\nprovince: {province}\ncity: {city}\nname: {entry.name}\nEND TARGET\n\nBEGIN EPISODES\n{step1.get(entry.name, {})}\nEND EPISODES\n\nBEGIN CLASSIFICATIONS\n{step2.get(entry.name, {})}\nEND CLASSIFICATIONS"
    if step == "step4":
        return f"BEGIN TARGET\nprovince: {province}\ncity: {city}\nname: {entry.name}\nEND TARGET\n\nBEGIN BIOGRAPHY TEXT\n{bio_text}\nEND BIOGRAPHY TEXT\n\nBEGIN EPISODES\n{step1.get(entry.name, {})}\nEND EPISODES"
    step3 = read_json(paths.step_results("step3_rank", province, city) / "judge_step3_ranks.json", {})
    roster_rows = read_csv(step0_dir / "step0_person_year_roster.csv")
    return f"BEGIN TARGET\nprovince: {province}\ncity: {city}\nname: {entry.name}\nEND TARGET\n\nBEGIN PERSON-YEAR ROSTER\n{roster_rows}\nEND PERSON-YEAR ROSTER\n\nBEGIN EPISODES\n{step1.get(entry.name, {})}\nEND EPISODES\n\nBEGIN CLASSIFICATIONS\n{step2.get(entry.name, {})}\nEND CLASSIFICATIONS\n\nBEGIN RANKS\n{step3.get(entry.name, {})}\nEND RANKS"


def run_llm_outputs(
    paths: ProjectPaths,
    province: str,
    city: str,
    entries: list[RosterEntry],
    step: str,
    step_dir: str,
    prompt_file: str,
    llm1_name: str,
    llm2_name: str,
    *,
    skip_llm: bool = False,
    force: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
    out_dir = paths.step_results(step_dir, province, city)
    llm1_path = out_dir / llm1_name
    llm2_path = out_dir / llm2_name
    llm1_all = {} if force else read_json(llm1_path, {})
    llm2_all = {} if force else read_json(llm2_path, {})
    if skip_llm:
        return llm1_all, llm2_all
    llm1_cfg, llm2_cfg, _ = default_llm_configs()
    system = prompt_text(paths, step_dir, prompt_file)
    for entry in entries:
        user = make_step_input(paths, province, city, entry, step)
        if entry.name not in llm1_all:
            llm1_all[entry.name] = call_or_error(llm1_cfg, system, user)
            write_json(llm1_path, llm1_all)
        if entry.name not in llm2_all:
            llm2_all[entry.name] = call_or_error(llm2_cfg, system, user)
            write_json(llm2_path, llm2_all)
    return llm1_all, llm2_all


def call_or_error(cfg: LLMConfig, system: str, user: str) -> dict[str, Any]:
    try:
        return chat_json(cfg, system, user)
    except Exception as exc:
        return {"error": str(exc)}


def judge_and_review(
    paths: ProjectPaths,
    province: str,
    city: str,
    entries: list[RosterEntry],
    step: str,
    step_dir: str,
    llm1_all: dict[str, Any],
    llm2_all: dict[str, Any],
    diff_name: str,
    review_name: str,
    judge_name: str,
) -> dict[str, Any]:
    out_dir = paths.step_results(step_dir, province, city)
    review_path = out_dir / review_name
    previous_review_rows = read_csv(review_path)
    diffs_all: dict[str, Any] = {}
    review_rows = []
    judge_all: dict[str, Any] = {}
    for entry in entries:
        left = llm1_all.get(entry.name, {})
        right = llm2_all.get(entry.name, {})
        if left.get("error") and right.get("error"):
            diffs = [{"字段": "_error", "llm1_value": left.get("error"), "llm2_value": right.get("error"), "严重程度": "HIGH"}]
            judge = {"result": {}, "_judge": {"mode": "manual_required", "confidence": 0, "reason": "Both LLMs failed.", "requires_manual_review": True, "field_decisions": diffs}}
        else:
            diffs = diff_records(step, left, right, STEP_FIELDS[step])
            judge = auto_judge(step, left, right, diffs)
        diffs_all[entry.name] = {"diffs": diffs, "verdict": "PASS" if not diffs else "NEEDS_REVIEW"}
        review_rows.extend(build_review_rows(step, province, city, entry.name, diffs, judge))
        judge_all[entry.name] = judge.get("result", {})
        judge_all[entry.name]["_judge"] = judge.get("_judge", {})
    write_json(out_dir / diff_name, diffs_all)
    review_rows = merge_existing_manual_decisions(review_rows, previous_review_rows)
    judge_all = apply_manual_decisions(step, judge_all, review_rows)
    write_csv(out_dir / review_name, review_rows, REVIEW_COLUMNS)
    write_json(out_dir / judge_name, judge_all)
    return judge_all
