from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03common"))

from city_pipeline_common.bio import numbered_bio_text
from city_pipeline_common.roster import expand_person_year, parse_roster
from city_pipeline_common.rules import city_aliases, normalize_province


def test_normalize_province_repairs_duplicate_suffix():
    assert normalize_province("广东省省") == "广东省"


def test_city_aliases_keep_project_city_and_formal_city():
    assert city_aliases("深圳") == ["深圳", "深圳市"]


def test_numbered_bio_text_uses_stable_line_ids():
    text = "第一行\n\n第二行"
    assert numbered_bio_text(text).splitlines() == ["L01: 第一行", "L02: 第二行"]


def test_parse_roster_and_expand_person_year():
    roster = Path(__file__).resolve().parent / "fixtures" / "深圳.txt"
    entries = parse_roster(roster)
    assert entries[0].province == "广东省"
    assert entries[0].city == "深圳"
    assert entries[0].role == "市长"
    years = expand_person_year(entries)
    first_person_years = [row["年份"] for row in years if row["姓名"] == entries[0].name]
    assert first_person_years == [1990, 1991, 1992]
