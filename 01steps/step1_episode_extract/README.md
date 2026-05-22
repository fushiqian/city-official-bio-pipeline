# Step 1 Episode Extract

目标：把完整履历拆成可追溯的最小事实单元 episode。

每条 episode 字段：

- `经历序号`
- `起始时间`
- `终止时间`
- `供职单位`
- `职务`
- `原文引用`

流程：

```text
履历预处理与编号
  -> LLM1 独立抽取
  -> LLM2 独立抽取
  -> schema/coverage 检查
  -> diff
  -> Judge 建议
  -> step1_disagreement_review.csv 人工决策
  -> judge_step1_episodes.json
```

输出：

- `results/{省份}/{城市}/step1_precheck.json`
- `results/{省份}/{城市}/step1_schema_check.csv`
- `results/{省份}/{城市}/step1_coverage_check.csv`
- `results/{省份}/{城市}/llm1_step1_episodes.json`
- `results/{省份}/{城市}/llm2_step1_episodes.json`
- `results/{省份}/{城市}/diff_step1_episodes.json`
- `results/{省份}/{城市}/step1_disagreement_review.csv`
- `results/{省份}/{城市}/judge_step1_episodes.json`

人工决策只允许：`use_llm1`、`use_llm2`、`use_judge`、`custom`。

