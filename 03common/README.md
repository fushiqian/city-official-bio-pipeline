# Common

这里放各 step 共享的 Python 包，入口是 `city_pipeline_common/`。

当前已落实：
- `io.py`: JSON/CSV/XLSX 读写、UTF-8-SIG CSV、目录创建。
- `paths.py`: 项目根目录、raw data、step results、final output 路径。
- `roster.py`: 书记/市长名单解析与 person-year 展开。
- `bio.py`: bio 文本查找、`深圳`/`深圳市` 目录别名、履历行编号。
- `llm.py`: LLM 配置、JSON 修复、重试、缓存式调用入口。
- `validation.py`: LLM1/LLM2 diff、Judge fallback、人工仲裁 CSV、人工决策合并。
- `rules.py`: 最终 38 列、组织/标志位/rank 取值、城市和省份规范化。
- `export.py`: 按 `00mgmt/final_excel_schema.md` 的 38 列生成最终长表。
- `step_runner.py`: Step 1-5 统一的 LLM1/LLM2/diff/Judge/人工仲裁框架。

标准运行形态：

```powershell
python 01steps/step0_prepare/code/run_step0_prepare.py --province 广东省 --city 深圳
python 01steps/step1_episode_extract/code/run_step1_episode_extract.py --province 广东省 --city 深圳
```

Step 1-5 运行后会生成 `stepN_disagreement_review.csv`。人工在该 CSV 里填写 `人工决策`：

```text
use_llm1
use_llm2
use_judge
custom
```

再次运行同一步时，程序会保留已填的人工字段，并把人工决策合并回 `judge_*.json`。
