# Project Instructions

## Read Order

1. Read `00mgmt/00_index.md`.
2. Read `00mgmt/01_agent_guide.md`.
3. Read the relevant task note under `00mgmt/tasks/`.

## Project Rules

- Do not delete historical materials unless explicitly requested.
- Do not put generated outputs in the project root.
- Keep step outputs under `01steps/*/results/`.
- Keep final QA-approved outputs under `06final_output/`.
- Keep shared code under `03common/city_pipeline_common/`.
- Keep raw/interim/reference data under `02raw_data/`.
- Treat `archive/`, `旧data/`, and `市党政关系/` as local legacy material unless the user explicitly asks to migrate it.

## Current Workflow

The active workflow is:

```text
Step 0 prepare
Step 1 episode extract
Step 2 classify location
Step 3 rank
Step 4 person labels
Step 5 career labels
Step 6 export Excel
Step 7 quality check
```

The final Excel schema is locked in `00mgmt/final_excel_schema.md`.

Internal `_source_line` is allowed in Step 1 judge JSON, but final Excel must only expose `原文引用`.
