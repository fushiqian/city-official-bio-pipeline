from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03common"))

from city_pipeline_common.export import build_final_rows
from city_pipeline_common.rules import FINAL_COLUMNS


def test_build_final_rows_preserves_final_schema_and_drops_source_line():
    roster = [{"年份": 1990, "省份": "广东省", "城市": "深圳", "姓名": "张三"}]
    step1 = {
        "张三": {
            "episodes": [
                {
                    "经历序号": 1,
                    "起始时间": "1989.01",
                    "终止时间": "1990.12",
                    "供职单位": "深圳市人民政府",
                    "职务": "市长",
                    "原文引用": "1989年任深圳市市长。",
                    "_source_line": "L03",
                }
            ]
        }
    }
    rows = build_final_rows(roster, step1, {}, {}, {}, {})
    assert list(rows[0].keys()) == FINAL_COLUMNS
    assert "_source_line" not in rows[0]
    assert rows[0]["原文引用"] == "1989年任深圳市市长。"
