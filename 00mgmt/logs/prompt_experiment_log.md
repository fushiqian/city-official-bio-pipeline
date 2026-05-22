# Prompt Experiment Log

记录 prompt、字段定义和模型设置的变化。

## 2026-05-21 初版 step prompts

目的：为当前 episode 长表 workflow 写入第一版可执行 prompt。

变更：

- Step 1：改为输出 `原文引用`，不再把 `source_line` 作为对外字段。
- Step 2：输出字段对齐最终 Excel：`组织标签`、`标志位`、`任职地（省）`、`任职地（市）`、`中央/地方`、`该条是市长`、`该条是书记`。
- Step 3：输出每条 `该条行政级别`，并汇总 `最终行政级别`。
- Step 4：限定为人物基础、教育、学习和落马风险标签。
- Step 5：重写为提拔、任职与升迁标签，不再复用人物标签 prompt。
- Step 7：新增 directness quality check prompt。
- Common validation：新增通用 LLM3/Judge 仲裁 prompt。

待测试：

- 用深圳 3-5 名复杂履历测试 Step 1 episode 覆盖率。
- 测试县级市、市辖区和副省级城市的 Step 2/3 误判率。
- 测试 Step 5 是否能区分本市提拔、本省提拔和外部调入。

## 2026-05-21 参考 province-official-bio-pipeline 重写

参考仓库：`HaipingXu/province-official-bio-pipeline`，已克隆到 `archive/reference_repos/province-official-bio-pipeline/` 作为只读参考。

参考要点：

- 使用 v9 的 `LLM1 + LLM2 -> diff -> judge -> merged/fixed result` 思路。
- Step 1 采用“极简事实提取”：只抽时间、单位、职务等事实字段，不混入分类或标签。
- Step 2 采用“组织标签 + 标志位 + 任职地”的固定 codebook 结构。
- Step 3 采用 rank prompt 的“机构定级、兼职就高、特殊机构、早期难以判断、推理链”逻辑。
- Step 4 参考其人物信息、学习、落马、升迁标签定义，但本项目将升迁/提拔拆到 Step 5。
- 保留 NBER w34834 的 measurement discipline：directness、accuracy、固定 schema、样本验证、prompt 实验记录。

本项目差异：

- 参考库 Step 1 使用 `source_line`；本项目按前期决定使用 `原文引用` 作为外显追溯字段，内部行号由预处理/代码保留，不进入最终 Excel。
- 参考库是省级主官；本项目是市级书记/市长 episode 长表，所以 Step 5 改写为市长/书记升迁、本市/本省提拔。
