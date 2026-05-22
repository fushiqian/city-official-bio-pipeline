# Step 5 Career Labels

目标：判断目标城市主官相关的提拔、任职和升迁标签。

输入：

- `01steps/step0_prepare/results/{省份}/{城市}/step0_person_year_roster.csv`
- `01steps/step1_episode_extract/results/{省份}/{城市}/judge_step1_episodes.json`
- `01steps/step2_classify_location/results/{省份}/{城市}/judge_step2_episode_classification.json`
- `01steps/step3_rank/results/{省份}/{城市}/judge_step3_ranks.json`

输出：

- `results/{省份}/{城市}/llm1_step5_career_labels.json`
- `results/{省份}/{城市}/llm2_step5_career_labels.json`
- `results/{省份}/{城市}/diff_step5_career_labels.json`
- `results/{省份}/{城市}/step5_disagreement_review.csv`
- `results/{省份}/{城市}/judge_step5_career_labels.json`

进入最终 Excel 的字段：`升迁_市长`、`升迁_书记`、`本省提拔`、`本市提拔`、`是否当过市长`、`是否当过书记`。
