# Step 4 Person Labels

目标：抽取人物基础、教育、学习和风险标签。

输入：

- 履历全文。
- `01steps/step1_episode_extract/results/{省份}/{城市}/judge_step1_episodes.json`
- 补充落马文本，如有。

输出：

- `results/{省份}/{城市}/llm1_step4_person_labels.json`
- `results/{省份}/{城市}/llm2_step4_person_labels.json`
- `results/{省份}/{城市}/diff_step4_person_labels.json`
- `results/{省份}/{城市}/step4_disagreement_review.csv`
- `results/{省份}/{城市}/judge_step4_person_labels.json`

进入最终 Excel 的字段：`出生年份`、`籍贯`、`籍贯（市）`、`少数民族`、`女性`、`全日制本科`、`本省学习`、`本市学习`、`是否落马`、`落马原因`、`备注栏`。
