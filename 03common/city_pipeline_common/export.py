from __future__ import annotations

from typing import Any

from .rules import FINAL_COLUMNS, rank_max


def by_name(data: dict[str, Any]) -> dict[str, Any]:
    return data if isinstance(data, dict) else {}


def build_final_rows(
    roster_rows: list[dict[str, Any]],
    episodes_by_name: dict[str, Any],
    class_by_name: dict[str, Any],
    ranks_by_name: dict[str, Any],
    person_by_name: dict[str, Any],
    career_by_name: dict[str, Any],
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    roster_by_name: dict[str, list[dict[str, Any]]] = {}
    for row in roster_rows:
        roster_by_name.setdefault(str(row.get("姓名", "")), []).append(row)
    for name, years in roster_by_name.items():
        eps = episodes_by_name.get(name, {}).get("episodes", [])
        classes = {str(x.get("经历序号") or x.get("episode_idx")): x for x in class_by_name.get(name, {}).get("classifications", [])}
        ranks = {str(x.get("经历序号") or x.get("episode_idx")): x for x in ranks_by_name.get(name, {}).get("ranks", [])}
        person_rank = ranks_by_name.get(name, {}).get("person_rank", {}).get("最终行政级别", "")
        if not person_rank:
            person_rank = rank_max([r.get("该条行政级别", "") for r in ranks.values()])
        person = person_by_name.get(name, {})
        career = career_by_name.get(name, {})
        for year_row in years:
            for ep in eps or [{}]:
                idx = str(ep.get("经历序号") or ep.get("episode_idx") or "")
                c = classes.get(idx, {})
                r = ranks.get(idx, {})
                row = {
                    "年份": year_row.get("年份", ""),
                    "省份": year_row.get("省份", ""),
                    "城市": year_row.get("城市", ""),
                    "姓名": name,
                    "出生年份": person.get("出生年份", ""),
                    "籍贯": person.get("籍贯", ""),
                    "籍贯（市）": person.get("籍贯（市）", ""),
                    "少数民族": person.get("少数民族", ""),
                    "女性": person.get("女性", ""),
                    "全日制本科": person.get("全日制本科", ""),
                    "升迁_市长": career.get("升迁_市长", ""),
                    "升迁_书记": career.get("升迁_书记", ""),
                    "本省提拔": career.get("本省提拔", ""),
                    "本市提拔": career.get("本市提拔", ""),
                    "本省学习": person.get("本省学习", ""),
                    "本市学习": person.get("本市学习", ""),
                    "是否当过市长": career.get("是否当过市长", ""),
                    "是否当过书记": career.get("是否当过书记", ""),
                    "最终行政级别": person_rank,
                    "经历序号": idx,
                    "起始时间": ep.get("起始时间", ""),
                    "终止时间": ep.get("终止时间", ""),
                    "组织标签": c.get("组织标签", ""),
                    "标志位": c.get("标志位", ""),
                    "该条行政级别": r.get("该条行政级别", r.get("final_rank", "")),
                    "供职单位": ep.get("供职单位", ""),
                    "职务": ep.get("职务", ""),
                    "原文引用": ep.get("原文引用", ""),
                    "争议未解决": r.get("争议未解决", ""),
                    "任职地（省）": c.get("任职地（省）", ""),
                    "任职地（市）": c.get("任职地（市）", ""),
                    "中央/地方": c.get("中央/地方", ""),
                    "": "",
                    "是否落马": person.get("是否落马", ""),
                    "落马原因": person.get("落马原因", ""),
                    "备注栏": person.get("备注栏", ""),
                    "该条是市长": c.get("该条是市长", ""),
                    "该条是书记": c.get("该条是书记", ""),
                }
                out.append({col: row.get(col, "") for col in FINAL_COLUMNS})
    return out

