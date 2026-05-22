from __future__ import annotations

import ast
import json
from typing import Any

from .io import read_csv


STEP_ARRAY_KEYS = {
    "step1": "episodes",
    "step2": "classifications",
    "step3": "ranks",
}

REVIEW_COLUMNS = [
    "review_id",
    "省份",
    "城市",
    "姓名",
    "问题类型",
    "严重程度",
    "经历定位",
    "字段",
    "llm1_value",
    "llm2_value",
    "judge_建议",
    "judge_value",
    "judge_置信度",
    "judge_理由",
    "人工决策",
    "人工_value",
    "人工说明",
    "处理人",
    "处理日期",
    "处理状态",
]


def normalize_value(value: Any) -> str:
    return str(value or "").replace(" ", "").replace("\u3000", "").strip()


def list_by_idx(items: list[dict[str, Any]], idx_key: str = "经历序号") -> dict[str, dict[str, Any]]:
    out = {}
    for i, item in enumerate(items, 1):
        idx = str(item.get(idx_key) or item.get("episode_idx") or i)
        out[idx] = item
    return out


def diff_records(step: str, left: dict[str, Any], right: dict[str, Any], fields: list[str]) -> list[dict[str, Any]]:
    key = STEP_ARRAY_KEYS.get(step)
    diffs: list[dict[str, Any]] = []
    if key:
        l_items = list_by_idx(left.get(key, []))
        r_items = list_by_idx(right.get(key, []))
        for idx in sorted(set(l_items) | set(r_items), key=lambda x: int(x) if x.isdigit() else x):
            l_item = l_items.get(idx, {})
            r_item = r_items.get(idx, {})
            if not l_item or not r_item:
                diffs.append({"经历序号": idx, "字段": "_episode", "llm1_value": l_item, "llm2_value": r_item, "严重程度": "HIGH"})
                continue
            for field in fields:
                if normalize_value(l_item.get(field)) != normalize_value(r_item.get(field)):
                    diffs.append({
                        "经历序号": idx,
                        "字段": field,
                        "llm1_value": l_item.get(field, ""),
                        "llm2_value": r_item.get(field, ""),
                        "严重程度": "HIGH" if field in {"职务", "标志位", "该条行政级别"} else "MEDIUM",
                    })
        return diffs
    for field in fields:
        if normalize_value(left.get(field)) != normalize_value(right.get(field)):
            diffs.append({"经历序号": "", "字段": field, "llm1_value": left.get(field, ""), "llm2_value": right.get(field, ""), "严重程度": "HIGH"})
    return diffs


def same_payload(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return left == right


def auto_judge(step: str, left: dict[str, Any], right: dict[str, Any], diffs: list[dict[str, Any]]) -> dict[str, Any]:
    if same_payload(left, right):
        return {"result": left, "_judge": {"mode": "same", "confidence": 100, "reason": "LLM1 and LLM2 are identical.", "requires_manual_review": False, "field_decisions": []}}
    return {
        "result": left if left else right,
        "_judge": {
            "mode": "fallback_llm1" if left else "llm2_only",
            "confidence": 70,
            "reason": "Automatic fallback before manual review.",
            "requires_manual_review": True,
            "manual_review_reason": "LLM outputs differ or only one output exists.",
            "field_decisions": diffs,
        },
    }


def build_review_rows(step: str, province: str, city: str, name: str, diffs: list[dict[str, Any]], judge: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    result = judge.get("result", {})
    for n, diff in enumerate(diffs, 1):
        idx = str(diff.get("经历序号", ""))
        field = str(diff.get("字段", ""))
        rows.append({
            "review_id": f"{step}_{name}_{n:04d}",
            "省份": province,
            "城市": city,
            "姓名": name,
            "问题类型": field,
            "严重程度": diff.get("严重程度", ""),
            "经历定位": idx,
            "字段": field,
            "llm1_value": diff.get("llm1_value", ""),
            "llm2_value": diff.get("llm2_value", ""),
            "judge_建议": judge.get("_judge", {}).get("mode", ""),
            "judge_value": get_payload_value(step, result, idx, field),
            "judge_置信度": judge.get("_judge", {}).get("confidence", ""),
            "judge_理由": judge.get("_judge", {}).get("reason", ""),
            "人工决策": "",
            "人工_value": "",
            "人工说明": "",
            "处理人": "",
            "处理日期": "",
            "处理状态": "",
        })
    return rows


def load_manual_decisions(path) -> dict[str, dict[str, str]]:
    return {row.get("review_id", ""): row for row in read_csv(path) if row.get("人工决策")}


def merge_existing_manual_decisions(review_rows: list[dict[str, Any]], previous_rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    previous = {row.get("review_id", ""): row for row in previous_rows if row.get("review_id")}
    manual_cols = ["人工决策", "人工_value", "人工说明", "处理人", "处理日期", "处理状态"]
    for row in review_rows:
        old = previous.get(row.get("review_id", ""))
        if not old:
            continue
        for col in manual_cols:
            if old.get(col):
                row[col] = old.get(col, "")
    return review_rows


def get_payload_value(step: str, payload: dict[str, Any], idx: str, field: str) -> Any:
    key = STEP_ARRAY_KEYS.get(step)
    if key:
        item = list_by_idx(payload.get(key, [])).get(str(idx), {})
        return item if field == "_episode" else item.get(field, "")
    return payload.get(field, "")


def parse_manual_value(value: Any) -> Any:
    text = str(value or "").strip()
    if not text:
        return ""
    if text[:1] in "[{":
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            try:
                return ast.literal_eval(text)
            except Exception:
                return text
    return text


def set_payload_value(step: str, payload: dict[str, Any], idx: str, field: str, value: Any) -> None:
    key = STEP_ARRAY_KEYS.get(step)
    if not key:
        payload[field] = value
        return
    items = payload.setdefault(key, [])
    by_idx = list_by_idx(items)
    item = by_idx.get(str(idx))
    if item is None:
        item = {"经历序号": idx}
        items.append(item)
    if field == "_episode" and isinstance(value, dict):
        item.clear()
        item.update(value)
    else:
        item[field] = value


def apply_manual_decisions(
    step: str,
    judge_all: dict[str, Any],
    review_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    allowed = {"use_llm1", "use_llm2", "use_judge", "custom"}
    applied = 0
    for row in review_rows:
        decision = str(row.get("人工决策", "")).strip()
        if not decision:
            continue
        if decision not in allowed:
            continue
        name = str(row.get("姓名", ""))
        field = str(row.get("字段", ""))
        idx = str(row.get("经历定位", ""))
        payload = judge_all.setdefault(name, {})
        judge_meta = payload.setdefault("_judge", {})
        if decision == "use_llm1":
            value = row.get("llm1_value", "")
        elif decision == "use_llm2":
            value = row.get("llm2_value", "")
        elif decision == "custom":
            value = parse_manual_value(row.get("人工_value", ""))
        else:
            value = row.get("judge_value", "")
        set_payload_value(step, payload, idx, field, parse_manual_value(value))
        judge_meta["mode"] = "manual_override"
        judge_meta["requires_manual_review"] = False
        judge_meta["manual_applied"] = True
        applied += 1
    if applied:
        for payload in judge_all.values():
            if isinstance(payload, dict):
                payload.setdefault("_judge", {})["manual_decision_count"] = applied
    return judge_all
