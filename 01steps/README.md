# Steps

本目录按 workflow step 自包含组织。每个 step 下放：

- `README.md`: 该 step 的输入、输出、运行方式和人工处理规则。
- `code/`: 该 step 专属脚本。
- `prompts/`: 需要 LLM 的 step 使用；非 LLM step 可省略或留空。
- `results/`: 运行结果，按 `省份/城市/` 细分。
- `tests/`: 小样本测试。

下游 step 只读取上游的 `judge_step*.json` 固化结果，不直接读取 LLM 原始输出。

