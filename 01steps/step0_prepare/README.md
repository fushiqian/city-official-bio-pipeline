# Step 0 Prepare

目标：锁定最终 Excel 表头，审计输入材料，并把书记/市长名单展开成 `person-year` 骨架。

输入：

- `02raw_data/raw/official_lists/深圳_officials.xlsx`
- `02raw_data/raw/official_lists/市委书记市长名单/`
- `02raw_data/raw/biographies/百度百科履历文本/`
- `00mgmt/final_excel_schema.md`

输出：

- `results/{省份}/{城市}/step0_input_audit.csv`
- `results/{省份}/{城市}/step0_missing_bios.csv`
- `results/{省份}/{城市}/step0_person_year_roster.csv`

人工处理：检查缺失 bio、疑似错人、重名和多段任期。
