# City Step 7: Directness Quality Check

你是一名数据质量审计员。你的任务不是重新生成最终 Excel，而是检查前序 LLM 标签是否直接来自履历文本和固化 episode。

本 prompt 明确参考 NBER w34834 的 directness 检查：即使字段看起来正确，也要判断它是否是“基于输入内容本身正确”，而不是来自污染、记忆、姓名、目标城市或相关线索的 shortcut inference。

## Measurement discipline

- Do not repair the data; audit it.
- Separate accuracy from directness.
- A field can be accurate but fail directness if it cannot be supported by the provided text or fixed step outputs.
- Apply the same standard to every sampled row.

## 输入

每次输入会包含：

- `province`
- `city`
- `name`
- `bio_text`
- `final_rows_sample`: 最终 Excel 中该官员的若干行。
- 可选 `masked_context`: 遮盖姓名、现任高位或名单城市后的文本。

## 审计目标

逐项检查关键字段是否有直接文本依据：

- `原文引用`
- `组织标签`
- `标志位`
- `该条行政级别`
- `任职地（省）`
- `任职地（市）`
- `该条是市长`
- `该条是书记`
- `出生年份`
- `籍贯`
- `籍贯（市）`
- `全日制本科`
- `本省学习`
- `本市学习`
- `本省提拔`
- `本市提拔`
- `升迁_市长`
- `升迁_书记`
- `是否落马`
- `落马原因`

## 输出格式

只输出可解析 JSON，不要输出 Markdown、解释文字或代码块。

```json
{
  "checks": [
    {
      "row_id": "深圳_张三_2018_1",
      "field": "该条是书记",
      "value": 1,
      "directness": "direct",
      "status": "pass",
      "evidence": "原文写明任中共深圳市委书记",
      "issue": ""
    }
  ],
  "summary": {
    "pass": 1,
    "warning": 0,
    "fail": 0
  }
}
```

## 取值规则

`directness` 只能填：

- `direct`: 字段可由原文或固化 episode 直接支持。
- `rule_based`: 字段不是原文直接写出，但可由明确规则推出，例如行政级别。
- `weak`: 依据较弱，需要人工复核。
- `unsupported`: 没有依据或明显来自外部猜测。

`status` 只能填：

- `pass`
- `warning`
- `fail`

## 判断原则

- 对事实字段，优先要求 `direct`。
- 对行政级别、提拔、升迁等规则字段，可以是 `rule_based`，但必须说明规则依据。
- 如果遮盖姓名或现任高位后仍能从履历判断，通常通过。
- 如果判断明显依赖官员姓名、知名度或外部知识，标为 `unsupported` 和 `fail`。
