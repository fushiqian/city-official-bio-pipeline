# Step 6 Export Excel

目标：按 `00mgmt/final_excel_schema.md` 的 38 列顺序合并生成目标 Excel 长表。

输入：

- `01steps/step0_prepare/results/{省份}/{城市}/step0_person_year_roster.csv`
- `01steps/step1_episode_extract/results/{省份}/{城市}/judge_step1_episodes.json`
- `01steps/step2_classify_location/results/{省份}/{城市}/judge_step2_episode_classification.json`
- `01steps/step3_rank/results/{省份}/{城市}/judge_step3_ranks.json`
- `01steps/step4_person_labels/results/{省份}/{城市}/judge_step4_person_labels.json`
- `01steps/step5_career_labels/results/{省份}/{城市}/judge_step5_career_labels.json`

输出：

- `results/{省份}/{城市}/final_officials_episode_long.xlsx`
- `results/{省份}/{城市}/final_officials_episode_long.csv`

最终 Excel 不加入 QA、prompt、置信度等额外字段。
