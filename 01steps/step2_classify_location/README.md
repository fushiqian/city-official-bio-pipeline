# Step 2 Classify Location

目标：对 Step 1 固化 episode 标注组织、职位、任职地和空间层级。

输入：

- `01steps/step1_episode_extract/results/{省份}/{城市}/judge_step1_episodes.json`
- `01steps/step0_prepare/results/{省份}/{城市}/step0_person_year_roster.csv`

输出：

- `results/{省份}/{城市}/llm1_step2_classification.json`
- `results/{省份}/{城市}/llm2_step2_classification.json`
- `results/{省份}/{城市}/diff_step2_classification.json`
- `results/{省份}/{城市}/step2_disagreement_review.csv`
- `results/{省份}/{城市}/judge_step2_episode_classification.json`

进入最终 Excel 的字段：`组织标签`、`标志位`、`任职地（省）`、`任职地（市）`、`中央/地方`、`该条是市长`、`该条是书记`。
