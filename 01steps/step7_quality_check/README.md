# Step 7 Quality Check

目标：提高最终 Excel 可信度，但不改变最终表头。

检查：

- schema check: 列名、列序、空表头 AG、字段数量。
- coverage check: 原文时间/职务关键词是否被 episode 覆盖。
- accuracy sample: 抽样人工核对。
- directness sample: 遮盖姓名、现任高位、名单城市后检查关键标签。
- reproducibility check: 同一输入重复运行是否生成同结构结果。

输出：

- `results/{省份}/{城市}/qa_schema_check.csv`
- `results/{省份}/{城市}/qa_coverage_check.csv`
- `results/{省份}/{城市}/qa_manual_review_sample.xlsx`
- `results/{省份}/{城市}/qa_directness_check.csv`

