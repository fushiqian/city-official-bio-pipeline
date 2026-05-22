# Task: 参考 GitHub 旧库与 NBER w34834 确定最终 Excel workflow

## 当前目标

目标是稳定生成用户给出的最终 Excel：一行是“某一年、某城市、某官员的一条履历 episode”。

当前阶段不做：

- dyad 面板。
- 回归变量。
- 城市经济结果合并。
- 额外分工指数。
- 任何不在目标 Excel 表头里的新列。

参考目标：

```text
深圳_officials.xlsx
sheet: 全部履历
one row = 某一年、某城市、某官员的一条履历 episode
```

最终表头以 `00mgmt/final_excel_schema.md` 为准。

## 参考来源如何使用

### GitHub/旧库

旧库可复用的是工程化流程：

- 按城市单元运行。
- 每一步产出固定中间文件。
- LLM1、LLM2 独立处理。
- diff 机械比较。
- Judge 裁决。
- 下游只读 judge 固化结果。
- 最终 Excel 只读取固化结果，不直接读取 LLM 原始输出。

### NBER w34834

NBER 文章的可借鉴点是：LLM 输出是“测量变量”，需要清楚定义、稳定执行、可验证。

落实到本项目：

- `schema lock`: 先锁定最终 Excel 字段，不边跑边加列。
- `standardized prompts`: 同一字段使用固定定义、固定输出 JSON schema。
- `accuracy checks`: 抽小样本人工核对关键字段。
- `directness checks`: 检查模型是否根据履历文本判断，而不是靠官员姓名、城市或模型外部知识猜。
- `experiment log`: prompt 改动和字段规则改动要记录。

验证结果进入中间审计文件，不进入最终 Excel 表头。

## Workflow Steps

### Step 0. 前期准备：锁表头、审计输入、展开名单

目标：正式处理履历前，准备好最终表结构、输入材料和基础 `person-year` 骨架。

输入：

```text
深圳_officials.xlsx 表头
书记/市长名单
百科履历文本
已有缺失 bio 记录
```

处理：

- 锁定最终 Excel 的列名、列序和取值口径。
- 检查缺失履历、空文本、重名、同一人多段任期、疑似错人文本。
- 将书记/市长任期展开为 `年份-省份-城市-姓名`。
- 保留名单职务和任期，供后续判断 `该条是市长`、`该条是书记`、升迁和提拔字段。

产出：

```text
00mgmt/final_excel_schema.md
step0_input_audit.csv
step0_missing_bios.csv
step0_person_year_roster.csv
```

### Step 1. 履历 episode 抽取

目标：把完整履历拆成可追溯的最小事实单元。

每条 episode 固定字段：

```text
经历序号
起始时间
终止时间
供职单位
职务
原文引用
```

拆分口径：

- 采用“最小事实单元”。
- 同一时间段出现党委、政府、人大政协、兼任、挂职、学习等多个实质经历时，要拆成多条。
- `原文引用` 直接附原始履历句子或行内容，不使用对外展示的 `source_line`。
- 内部可以保留行号用于程序定位，但最终字段以 `原文引用` 为准。

子流程：

```text
履历预处理与编号
  -> LLM1 独立抽取
  -> LLM2 独立抽取
  -> schema/coverage 机械检查
  -> diff 生成不一致
  -> LLM3/Judge 给仲裁建议
  -> 生成 step1_disagreement_review.csv
  -> 人工在不一致表中决策
  -> 合并生成 judge_step1_episodes.json
```

Step 1 过程文件：

```text
step1_precheck.json
step1_schema_check.csv
step1_coverage_check.csv
llm1_step1_episodes.json
llm2_step1_episodes.json
diff_step1_episodes.json
step1_disagreement_review.csv
judge_step1_episodes.json
```

#### Step 1 人工仲裁表

人工主要在 `step1_disagreement_review.csv` 中处理分歧。每一行是一处不一致，展示 LLM1、LLM2 和 Judge 三方结果。

核心字段：

```text
review_id
省份
城市
姓名
问题类型
严重程度
经历定位
字段
原文引用候选

llm1_经历序号
llm1_起始时间
llm1_终止时间
llm1_供职单位
llm1_职务
llm1_原文引用

llm2_经历序号
llm2_起始时间
llm2_终止时间
llm2_供职单位
llm2_职务
llm2_原文引用

judge_建议
judge_起始时间
judge_终止时间
judge_供职单位
judge_职务
judge_原文引用
judge_置信度
judge_理由

人工决策
人工_起始时间
人工_终止时间
人工_供职单位
人工_职务
人工_原文引用
人工说明
处理人
处理日期
处理状态
```

`人工决策` 只允许：

```text
use_llm1
use_llm2
use_judge
custom
```

人工规则：

- 如果 LLM1 对，填 `use_llm1`。
- 如果 LLM2 对，填 `use_llm2`。
- 如果 Judge 对，填 `use_judge`。
- 如果三者都不完全对，填 `custom`，并填写人工字段。
- 如果无法判断，`处理状态` 填 `无法判断`，保留 Judge 结果并标记争议。

人工仲裁后，程序把决策合并回完整 episode 结果，输出最终：

```text
judge_step1_episodes.json
```

后续所有步骤只读取这个文件。

### Step 2. Episode 分类与任职地

目标：对 Step 1 固化 episode 进行组织、职位和空间标注。

输入：

```text
judge_step1_episodes.json
step0_person_year_roster.csv
```

处理：

- 判断 `组织标签`。
- 判断 `标志位`。
- 判断 `任职地（省）`、`任职地（市）`。
- 判断 `中央/地方`。
- 判断 `该条是市长`、`该条是书记`。

产出：

```text
llm1_step2_classification.json
llm2_step2_classification.json
diff_step2_classification.json
step2_disagreement_review.csv
judge_step2_episode_classification.json
```

人工仲裁方式与 Step 1 一致：在不一致 CSV 中选择 `use_llm1/use_llm2/use_judge/custom`。

### Step 3. 行政级别判断

目标：生成每条 episode 的行政级别，以及官员最终行政级别。

输入：

```text
judge_step1_episodes.json
judge_step2_episode_classification.json
```

处理：

- 判断 `该条行政级别`。
- 从全部 episode 汇总 `最终行政级别`。
- 对普通地级市、副省级城市、直辖市区县、中央部委、省级机关等规则单独处理。
- 不因名单身份倒推级别。

产出：

```text
llm1_step3_ranks.json
llm2_step3_ranks.json
diff_step3_ranks.json
step3_disagreement_review.csv
judge_step3_ranks.json
```

进入最终 Excel：

```text
该条行政级别
最终行政级别
争议未解决
```

### Step 4. 人物基础、教育与风险标签

目标：生成个人层面的基础、教育、学习和风险字段。

输入：

```text
履历全文
judge_step1_episodes.json
补充落马文本（如有）
```

处理：

- 抽取 `出生年份`。
- 抽取 `籍贯`、`籍贯（市）`。
- 判断 `少数民族`、`女性`。
- 判断 `全日制本科`。
- 判断 `本省学习`、`本市学习`。
- 判断 `是否落马`。
- 摘录 `落马原因`。
- 写入必要 `备注栏`。

产出：

```text
llm1_step4_person_labels.json
llm2_step4_person_labels.json
diff_step4_person_labels.json
step4_disagreement_review.csv
judge_step4_person_labels.json
```

进入最终 Excel：

```text
出生年份
籍贯
籍贯（市）
少数民族
女性
全日制本科
本省学习
本市学习
是否落马
落马原因
备注栏
```

### Step 5. 提拔、任职与升迁标签

目标：生成与目标城市主官经历相关的人物标签。

输入：

```text
step0_person_year_roster.csv
judge_step1_episodes.json
judge_step2_episode_classification.json
judge_step3_ranks.json
```

处理：

- 判断 `本省提拔`。
- 判断 `本市提拔`。
- 判断 `是否当过市长`。
- 判断 `是否当过书记`。
- 判断 `升迁_市长`。
- 判断 `升迁_书记`。

产出：

```text
llm1_step5_career_labels.json
llm2_step5_career_labels.json
diff_step5_career_labels.json
step5_disagreement_review.csv
judge_step5_career_labels.json
```

进入最终 Excel：

```text
升迁_市长
升迁_书记
本省提拔
本市提拔
是否当过市长
是否当过书记
```

### Step 6. 合并生成目标 Excel 长表

目标：严格按最终 Excel 表头生成结果。

输入：

```text
step0_person_year_roster.csv
judge_step1_episodes.json
judge_step2_episode_classification.json
judge_step3_ranks.json
judge_step4_person_labels.json
judge_step5_career_labels.json
```

处理：

- 以 `年份-省份-城市-姓名` 为骨架。
- 拼接该官员全部 episode。
- 按 `final_excel_schema.md` 的 38 列顺序导出。
- 最终 Excel 不加入 QA、prompt、置信度等额外字段。

产出：

```text
final_officials_episode_long.xlsx
final_officials_episode_long.csv
```

工作导出位置：

```text
01steps/step6_export_excel/results/{省份}/{城市}/
```

通过 Step 7 QA 后的最终交付位置：

```text
06final_output/
```

### Step 7. 质量检查与 NBER 式验证

目标：提高最终 Excel 可信度，但不改变最终表头。

处理：

- `schema check`: 检查列名、列序、空表头 AG、字段数量。
- `coverage check`: 检查原文有时间/职务关键词的行是否被 episode 覆盖。
- `accuracy sample`: 抽样人工核对 episode、教育、提拔、升迁、行政级别。
- `directness sample`: 对少量样本遮盖姓名、现任高位、名单城市，检查关键标签是否仍来自履历事实。
- `reproducibility check`: 同一输入重复运行是否生成同结构结果。
- `prompt experiment log`: 记录 prompt 和字段规则变更。

产出：

```text
qa_schema_check.csv
qa_coverage_check.csv
qa_manual_review_sample.xlsx
qa_directness_check.csv
prompt_experiment_log.md
```

这些文件不合并进最终 Excel。

## 文件接口

最终表 schema：

```text
00mgmt/final_excel_schema.md
```

每一步固化结果统一命名：

```text
judge_step1_episodes.json
judge_step2_episode_classification.json
judge_step3_ranks.json
judge_step4_person_labels.json
judge_step5_career_labels.json
```

每一步人工交互统一命名：

```text
step{N}_disagreement_review.csv
```

人工决策统一取值：

```text
use_llm1
use_llm2
use_judge
custom
```

最终交付：

```text
final_officials_episode_long.xlsx
final_officials_episode_long.csv
```

## 测试计划

- 用深圳样本先跑 3-5 个复杂履历官员。
- 手动核对 Step 1 是否漏掉学习、挂职、兼任、书记、市长、副市长、常委等关键经历。
- 检查不一致表是否能清楚展示 LLM1、LLM2、Judge 三方结果。
- 人工分别测试 `use_llm1/use_llm2/use_judge/custom` 四种决策能否正确合并。
- 检查最终 Excel 是否严格 38 列，列名列序与 `深圳_officials.xlsx` 一致。
- 检查 `原文引用` 是否直接附着原文内容，而不是行号。
- 检查下游 Step 2-5 只读取 judge 固化结果，不读取原始 LLM 输出。

## Assumptions

- 最终目标是 episode 长表，不做 dyad、回归或额外指标。
- `原文引用` 取代对外展示的 `source_line`。
- 内部可以保留行号用于程序定位，但不进入最终 Excel。
- 人工仲裁在不一致 CSV 中直接完成，不以单独 override 表作为主要交互入口。
- 普通分歧由 Judge 建议，重大分歧由人工选择或自定义。
