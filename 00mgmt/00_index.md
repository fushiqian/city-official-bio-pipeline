# 市级党政分工项目索引

## 当前定位

本项目研究城市层面市委书记与市长的职业经历、分工结构和治理绩效。当前已有材料主要包括：

- `旧data/`: 旧版城市单元履历结构化 pipeline、prompt、文档、输出和测试。
- `市党政关系/`: 早期 Stata 数据、回归代码和汇报材料。
- `02raw_data/raw/official_lists/深圳_officials.xlsx`: 当前目标 Excel schema 和深圳样本表。
- `02raw_data/`: 新一轮数据整理的统一入口，合并原 `raw_data`/`data` 思路。
- `06final_output/`: 通过 Step 7 QA 后的最终交付结果出口。

## 管理文件

- `00mgmt/01_agent_guide.md`: 后续 Codex 会话优先读取的项目规则。
- `00mgmt/tasks/2026-05-20_workflow_measurement_design.md`: 参考 NBER w34834 调整 workflow 的任务说明和设计草案。
- `00mgmt/final_excel_schema.md`: 根据目标 Excel `深圳_officials.xlsx` 整理的最终 episode 长表 schema。
- `01steps/`: 新 workflow 的 step 自包含目录；每个 step 下有 `code/`、`results/`、`tests/`，LLM step 另有 `prompts/`。
- `03common/`: 共享代码模块占位，包括 IO、LLM、名单解析、验证和规则。
- `02raw_data/`: 原始数据、可复用中间数据和参考数据入口；step 输出不放这里。
- `06final_output/`: 最终交付结果出口。

## 当前优先任务

1. 把最终交付锁定为目标 Excel：一行是某一年、某城市、某官员的一条履历 episode。
2. 参考 GitHub 旧库保留多模型、diff、judge、checkpoint 的工程化 workflow。
3. 参考 NBER w34834，把 LLM 输出当作测量变量，增加 schema lock、人工抽样验证和 directness 检查。
4. 暂不做 dyad 面板、城市经济结果合并、selection analysis、回归或额外分工指数。
5. 采用 step 自包含目录结构；旧名单和百科履历已并入 `02raw_data/`，旧输出已进入 `archive/legacy_outputs/`。
