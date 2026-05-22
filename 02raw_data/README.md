# 02raw_data

本目录是项目唯一的数据入口，合并原先的 `raw_data`/`05data` 思路。

## 目录

- `raw/official_lists/`: 原始名单和目标 Excel 样本。
- `raw/biographies/`: 原始履历文本。
- `raw/external_supplements/`: 补充文本，如落马信息。
- `interim/`: 可复用的中间数据，如标准化名单、编号履历。
- `reference/`: 城市层级、行政级别、组织规则等参考表。

## 规则

- Step 运行结果不放这里；统一放在 `01steps/{step_name}/results/`。
- 最终交付结果不放这里；统一放在 `06final_output/`。
- 原始数据尽量不覆盖，清洗或标准化结果放入 `interim/`。

