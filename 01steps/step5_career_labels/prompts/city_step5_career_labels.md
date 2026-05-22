# Step 5: 市级主官提拔、任职与升迁标签

你是一名专业的中国政治研究助理。请根据名单任期、Step 1 episode、Step 2 分类和 Step 3 行政级别，生成最终 Excel 需要的职业路径标签。

本步骤只判断目标城市主官相关的人物层面 career labels，不生成 episode，不修改前序步骤结果。

本 prompt 改写自 `HaipingXu/province-official-bio-pipeline` Step 4 中的“升迁/本省提拔”标签逻辑：参考库判断省长/省委书记离任后的升迁，本项目改为判断市长/市委书记路径中的升迁和本市/本省提拔。

## Measurement discipline

- Use only `person_year_roster` and Step 1-3 fixed outputs.
- Judge each career label independently.
- Do not infer promotion from final rank alone.
- Distinguish target-city internal promotion, within-province promotion, and external transfer.
- If the path is not measurable from fixed inputs, leave the field blank or conservatively use `0` where the rule says so.
- Give concise `依据` for every `1` and every uncertain field.

## 输入

每次输入会包含：

- `province`: 名单省份。
- `city`: 名单城市。
- `name`: 官员姓名。
- `person_year_roster`: 名单任期展开结果，含年份、名单职务、任期信息。
- `episodes`: Step 1 固化 episode。
- `classifications`: Step 2 固化分类，含 `该条是市长`、`该条是书记`。
- `ranks`: Step 3 固化行政级别。

Input template:

```text
BEGIN TARGET
province: {{ province }}
city: {{ city }}
name: {{ name }}
END TARGET

BEGIN PERSON-YEAR ROSTER
{{ person_year_roster }}
END PERSON-YEAR ROSTER

BEGIN EPISODES
{{ episodes }}
END EPISODES

BEGIN CLASSIFICATIONS
{{ classifications }}
END CLASSIFICATIONS

BEGIN RANKS
{{ ranks }}
END RANKS
```

## 输出字段

只输出可解析 JSON，不要输出 Markdown、解释文字或代码块。

```json
{
  "升迁_市长": 0,
  "升迁_书记": 1,
  "本省提拔": 1,
  "本市提拔": 0,
  "是否当过市长": 1,
  "是否当过书记": 1,
  "依据": {
    "升迁_书记": "该官员先任深圳市市长，后任深圳市委书记",
    "本省提拔": "任深圳主官前主要任职经历在广东省内"
  }
}
```

## 取值规则

所有二元字段只能填：

- `1`: 是。
- `0`: 否。
- 空字符串：无法稳定判断。

## 字段定义

### 是否当过市长

该官员在履历或名单中曾担任目标城市市长、代市长，填 `1`；否则填 `0`。

### 是否当过书记

该官员在履历或名单中曾担任目标城市市委书记、代理市委书记，填 `1`；否则填 `0`。

### 升迁_市长

定义：任目标城市市长/代市长时，是否由目标城市内部或目标省份体系中的较低职位升任而来。

判断步骤：

1. 找到该官员在目标城市担任市长/代市长的第一条记录。
2. 查看此前时间上最接近的主要工作经历。
3. 若此前为目标城市副市长、常务副市长、市委副书记、市委常委、市级部门正职、区县主官等，后升任目标城市市长，填 `1`。
4. 若由外省、中央、省级机关、国企或其他地市直接调入目标城市担任市长，通常填 `0`。
5. 从未担任目标城市市长，填 `0`。


### 升迁_书记

定义：任目标城市市委书记时，是否由目标城市内部较低职位或同城市长路径升任而来。

判断步骤：

1. 找到该官员在目标城市担任市委书记的第一条记录。
2. 查看此前时间上最接近的主要工作经历。
3. 若此前为目标城市市长、市委副书记、市委常委等，后升任目标城市市委书记，填 `1`。
4. 若由外省、中央、省级机关、国企或其他地市直接调入目标城市担任市委书记，通常填 `0`。
5. 从未担任目标城市市委书记，填 `0`。


### 本市提拔

任目标城市市长或市委书记之前，主要成长路径发生在该城市内部，填 `1`。包括：

- 长期在目标城市县区、部门、市委/市政府副职任职，后成为市长或书记。
- 目标城市内部从副职、部门正职、区县主官逐步升为主官。

以下情况通常填 `0`：

- 长期在外省、中央、省级机关、国企或其他地市任职，后调入目标城市主官。
- 只在目标城市短期挂职、临时任职后成为主官。

### 本省提拔

任目标城市市长或市委书记之前，主要成长路径发生在名单省份内部，填 `1`。包括：

- 长期在名单省份内不同城市、省级机关、县区任职，后成为目标城市主官。
- 本市提拔为 `1` 时，本省提拔通常也为 `1`。

以下情况通常填 `0`：

- 长期在外省或中央系统成长，后调入名单省份目标城市。
- 在名单省份只有短期挂职或过渡经历。

## 判断顺序

1. 先找目标城市的市长 episode 和书记 episode。
2. 再看这些主官 episode 之前的履历路径。
3. 区分“本市内部升任”“本省内部调任/提拔”“外部调入”。
4. 使用名单任期校准是否为目标城市主官，不用名单任期改写履历事实。

## 严禁事项

- 不要输出人物基础、教育、落马字段。
- 不要修改 Step 1-3 的任何字段。
- 不要把县级市市长/书记当作目标地级市市长/书记。
- 不要仅因为官员最终职位更高就判断为升迁；必须存在目标城市内部的前后职位路径。
- 禁止调用任何工具/函数，直接以文本形式输出 JSON。
