# Step 3 Rank

目标：判断每条 episode 的行政级别，并汇总官员最终行政级别。

输入：

- `01steps/step1_episode_extract/results/{省份}/{城市}/judge_step1_episodes.json`
- `01steps/step2_classify_location/results/{省份}/{城市}/judge_step2_episode_classification.json`

输出：

- `results/{省份}/{城市}/llm1_step3_ranks.json`
- `results/{省份}/{城市}/llm2_step3_ranks.json`
- `results/{省份}/{城市}/diff_step3_ranks.json`
- `results/{省份}/{城市}/step3_disagreement_review.csv`
- `results/{省份}/{城市}/judge_step3_ranks.json`

进入最终 Excel 的字段：`该条行政级别`、`最终行政级别`、`争议未解决`。
