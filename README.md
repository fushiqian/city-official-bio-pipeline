# City Official Bio Pipeline

Municipal official biography workflow for producing an episode-level long Excel table of city party secretaries and mayors.

Repository: <https://github.com/fushiqian/city-official-bio-pipeline.git>

## Purpose

This project converts city official rosters and biography text into a fixed 38-column Excel schema. The workflow follows a measurement-oriented design:

1. Lock the final Excel schema.
2. Audit raw rosters and biography coverage.
3. Extract biography episodes with two independent LLM passes.
4. Diff the two LLM outputs.
5. Use a judge step plus human arbitration CSV.
6. Freeze `judge_*.json` outputs for downstream steps.
7. Export the final long Excel and run QA checks.

The first validation sample is `广东省/深圳`.

## Folder Layout

```text
00mgmt/          Project notes, schema, task design, agent guide
01steps/         Step-by-step runnable workflow
02raw_data/      Local raw/interim/reference data, ignored by Git by default
03common/        Shared Python package used by all steps
04discussions/   Workflow and validation notes
06final_output/  Final QA-approved delivery outputs, ignored by Git by default
archive/         Legacy/reference material, ignored by Git by default
```

Each step is self-contained:

```text
01steps/stepN_xxx/
  README.md
  code/
  prompts/       Only for LLM steps
  results/       Generated outputs, ignored by Git
  tests/
```

## Install

Use Python 3.11 or newer.

```powershell
cd "C:\Users\Fu\Desktop\研究\3 研究_未来\4 市级党政分工"
python -m pip install -r requirements.txt
```

## Configure LLM Access

Copy `.env.example` to `.env` and fill in local credentials:

```powershell
Copy-Item .env.example .env
```

The workflow uses three logical model configs:

```text
LLM1_API_KEY / LLM1_MODEL / LLM1_BASE_URL
LLM2_API_KEY / LLM2_MODEL / LLM2_BASE_URL
JUDGE_API_KEY / JUDGE_MODEL / JUDGE_BASE_URL
```

`LLM1` and `LLM2` should be independent extraction/classification passes. `JUDGE` is used for arbitration metadata and review suggestions.

## Run A Small Sample

Start with Step 0 and a small Step 1 sample:

```powershell
python 01steps\step0_prepare\code\run_step0_prepare.py --province 广东省 --city 深圳 --limit 5
python 01steps\step1_episode_extract\code\run_step1_episode_extract.py --province 广东省 --city 深圳 --limit 5
```

After Step 1, inspect:

```text
01steps/step1_episode_extract/results/广东省/深圳/step1_disagreement_review.csv
```

Fill `人工决策` with one of:

```text
use_llm1
use_llm2
use_judge
custom
```

If `custom`, fill `人工_value`. Re-run the same step to merge human decisions into `judge_step1_episodes.json`.

## Full Step Order

```powershell
python 01steps\step0_prepare\code\run_step0_prepare.py --province 广东省 --city 深圳
python 01steps\step1_episode_extract\code\run_step1_episode_extract.py --province 广东省 --city 深圳
python 01steps\step2_classify_location\code\run_step2_classify_location.py --province 广东省 --city 深圳
python 01steps\step3_rank\code\run_step3_rank.py --province 广东省 --city 深圳
python 01steps\step4_person_labels\code\run_step4_person_labels.py --province 广东省 --city 深圳
python 01steps\step5_career_labels\code\run_step5_career_labels.py --province 广东省 --city 深圳
python 01steps\step6_export_excel\code\run_step6_export_excel.py --province 广东省 --city 深圳
python 01steps\step7_quality_check\code\run_step7_quality_check.py --province 广东省 --city 深圳
```

Promote final outputs after QA:

```powershell
python 01steps\step6_export_excel\code\run_step6_export_excel.py --province 广东省 --city 深圳 --promote-final
```

## Tests

```powershell
python -m pytest 01steps\step0_prepare\tests 01steps\step6_export_excel\tests
```

Current baseline:

```text
5 passed
```

## GitHub Setup

If this folder is not yet a Git repository:

```powershell
git init
git remote add origin https://github.com/fushiqian/city-official-bio-pipeline.git
git add .
git commit -m "Initialize city official bio pipeline"
git branch -M main
git push -u origin main
```

Before committing, check what will be included:

```powershell
git status --short
```

Raw data, generated results, final outputs, cache files, `.env`, legacy folders, and local spreadsheets are ignored by default.
