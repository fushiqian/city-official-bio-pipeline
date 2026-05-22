# Agent Guide

## 读取顺序

每次进入项目后先读：

1. `00mgmt/00_index.md`
2. `00mgmt/01_agent_guide.md`
3. `00mgmt/tasks/` 下与当前请求最相关的任务说明

## 工作原则

- 不删除历史材料。
- 不把生成输出放在项目根目录。
- 目录迁移前先给出 move plan，再执行。
- Stata、Python、Markdown 中的路径迁移必须同步更新。
- 旧版代码和数据先视为 archive 候选，不直接覆盖。

## 当前目标骨架

```text
00mgmt/       # 项目管理、任务说明、agent guide、运行日志
01steps/      # step 自包含目录：code/prompts/results/tests
02raw_data/   # raw/interim/reference 数据
03common/     # 共享代码模块
04discussions/# workflow、验证和旧报告讨论
archive/      # 旧版或不确定材料
06final_output/# 最终交付结果
```

## 本轮状态

已创建 step 自包含目录框架和 README；已将旧名单/百科履历并入 `02raw_data/`，旧输出并入 `archive/legacy_outputs/`。尚未迁移旧代码。
