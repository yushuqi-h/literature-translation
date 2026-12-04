---
name: literature-translation
description: 科研文献翻译（英译中为主，也支持中译英）。当用户要求把论文、摘要、章节或段落翻译成另一种语言，并要求术语统一、段落级双语对照、数字/单位/公式/引用编号保留、每段译文可回溯原文时使用。不用于润色、改写、总结或纯内容问答。
---

# 科研文献翻译：术语锁定 + 分段双语对照 + 译文核验

把科研论文翻译成目标语言，交付「段落级双语对照 + 术语表 + 可回溯译法依据 + 自检报告」，并保证翻译后数字、单位、公式、引用编号、否定与限定关系与原文一致。默认方向为**英文→中文**；若 `task.md` 或 `case.json` 明确要求反方向（中译英），则按反方向执行。

## 何时使用 / 何时不使用

**触发**：任务要求「翻译 / 中译 / 英译 / 双语对照 / 术语表 / 译文核验 / 段落翻译」时。

**不触发**：仅润色、改写、总结、问答、格式排版，而任务没有明确要求产出译文时，不做整段翻译，只回答用户问题。

## 输入与读取顺序

1. 先读 `/input/case.json`：取得 `case_id`、`output_contract`（或 `output_schema` / `required_fields`，若存在）、材料路径、任务说明。
2. 再读 `/input/task.md`（或 case 内指向的任务文件）：确认本次的翻译范围、方向、目标语言、体裁与受众。
3. 定位原文材料：可能是 PDF（`environment/reference/paper.pdf` 或 case 内 `material` 字段指向的路径），也可能是纯文本 / Markdown 摘录。**以实际文件内容为准，不依据文件名或领域标签猜测内容。**
4. 工作目录用 `/app/work`（存放中间产物：抽取文本、术语草稿、自检日志）；最终交付写到 `/app/output`。

## 核心工作流（按顺序执行，不可跳步）

### 第 0 步：识别契约与边界

- 从 `case.json` 读出 `case_id` 与 `output_contract`（若有）。把契约里要求的每个字段都记录下来，最终 `result.json` 必须包含全部字段，且保留原名。
- 确定翻译范围：整篇 / 指定章节 / 指定段落区间 / 摘要 / 图注表头。范围未写明的，默认覆盖材料中所有正文段落、图题、表题与表头；参考文献列表按「原文照录 + 可选译名」处理，不作为正文翻译。
- 确定方向与目标语言。默认 `en→zh`（英译中）。

### 第 1 步：提取原文与版面证据

- 若为 PDF：用可用的 PDF 文本提取工具（如 `pdftotext -layout` 或平台 `pdf-text-tool`）逐页提取；对无文字层的扫描页用 OCR 工具，并标注「OCR 结果，需人工复核」。
- 记录每条文本的**位置证据**：页码（物理页）、段落序号、栏位（双栏时）、所属章节。
- 保留页眉页脚但**单独标注**，不混入正文；跨页、跨栏、跨章节的段落在切分时合并为同一单元并记录「跨页：p3–p4」。
- 公式（LaTeX 或 `$...$`）、图表编号（Fig. 1、Table 2）、引用标记（`[12]`、`(Smith et al., 2020)`）在提取层就单独标记，翻译时原样保留。

### 第 2 步：建立并锁定术语表

1. 从标题、摘要、关键词、正文首次出现处抽取领域术语：专业名词、缩写、方法名、化合物/物种/设备/算法名、机构名、人名地名。
2. 每条术语确定**唯一目标译名**，写入术语表；同义混用、缩写全称关系在表内显式注明：
   - `source_term`（原文，含大小写/连字符/缩写原样）
   - `target_term`（锁定译名）
   - `first_occurrence`（首次出现的段号/页码）
   - `note`（译法依据或需人工确认的理由）
3. 缩写规则：首次出现处用「全称（缩写）」给出译文，之后只写缩写；缩写本身（如 `DFT`、`MRI`）若无通用中文缩写则保留原文缩写，但全称给出译文。
4. **锁定后全篇执行**：后续所有翻译必须使用术语表内的译名，不得临时换用同义译名。术语表写为 `resources/glossary-template.json` 同格式的 JSON 数组。
5. 术语表内部冲突（同一概念两个译名）必须当场解决并记录理由；无法判断的列入「待人工确认」。

### 第 3 步：切分翻译单元

- 以**语义边界**切分：标题、摘要、各章节标题、正文段落、图题、表题/表头、公式行、脚注、参考文献条目各自成段。
- 每个单元分配唯一段号（`S1, S2, …`），段号与原文一一对应，不重不漏；句子边界在单元内保留（用 `‖` 或换行分隔），便于逐句回看。
- 长文分批翻译：每次携带「已锁定术语表 + 上一段末尾 1–2 句上下文」续译，避免跨页漏译与重复。

### 第 4 步：逐段翻译（硬规则）

每段译文必须满足：

1. **数字与单位**：数值、小数、百分号、上下标单位（如 `12.5 mg/kg`、`37 °C`、`p < 0.05`）原样保留，不换算、不四舍五入、不改单位。
2. **公式与符号**：LaTeX 公式、希腊字母、上下标、化学式**逐字保留**，不得改写或「意译」。
3. **引用与图表指向**：`[12]`、`(Author, Year)`、`Fig. 1`、`Table 2`、`Eq. (3)` 等标记保留编号与指向，不重排、不增删。
4. **否定与限定**：`not / no / never / unlikely`、`may / might / could / possibly / likely`、`suggest / indicate / appear to` 与 `demonstrate / prove / establish` 的强度差异要保留；不得把「提示/表明」翻成「证明」，也不得把「证明」弱化成「提示」。
5. **逻辑关系**：因果（because / thus / therefore / consequently）、让步（although / however / whereas）、条件（if / unless / provided that）、范围（all / most / some / few）关系保持原文强度。
6. **指代**：代词（it / this / these / the former / the latter）要落到明确指代对象，必要时补出指代对象但不新增原文没有的事实。
7. **术语一致**：使用第 2 步锁定的译名；标题、摘要、正文、图注、结论中的同一概念译名必须完全一致。

译文风格：符合目标语言学术文体，正式、客观、信息密度高；不口语化、不宣传化、不添加原文没有的评价。

### 第 5 步：译文核验（自检，翻译完成后必做）

先把第 4 步产出的「段号 + 源文 + 译文」写成中间 JSON `/app/work/segments.json`（元素 `{"id","source_text","translation"}`），再用 `scripts/verify_translation.py` 做确定性检查，并逐条人工复核脚本报出的差异：

1. **完整性**：每个源段号都有译文，无漏段、无重复段号、无串位。
2. **数字/单位**：提取源文与译文中的数值、单位、百分号、统计量，逐一比对。
3. **引用/图表/公式编号**：`[n]`、`Fig./Table/Eq.` 编号在源文与译文中出现集合一致。
4. **术语一致率**：术语表中每个源术语的锁定译名在全部译文中出现一致，无同义替换。
5. **否定/限定词**：源文中的否定词、情态动词、限定词在译文中都有对应表达。

脚本无法判定的语义项（指代、逻辑关系、译法是否贴切）由模型逐段回读确认。所有不确定处写入 `uncertainty`，不得含糊带过。

### 第 6 步：写出交付文件到 `/app/output`

1. `translation.md` —— 可编辑的双语对照稿（Markdown），每段含：`[段号] 源文 / 译文 / 位置(页码·段落) / 备注`。
2. `glossary.json` —— 术语表（JSON 数组，格式见下）。
3. `verification.md` —— 自检报告（数字、引用、术语、完整性四类检查结果 + 待人工确认清单）。
4. `result.json` —— 结构化结果，**必须包含 `case_id` 与 `output_contract` 里的全部字段**，并按下面 schema 输出。

## 术语表规范（JSON）

字段：`source_term`（原文，保留大小写/连字符/缩写）、`target_term`（锁定译名）、`first_occurrence`（首次出现的段号/页码）、`note`（译法依据或待确认理由）。

示例（示意，非正式案例）：

```json
[
  {"source_term": "density functional theory", "target_term": "密度泛函理论", "first_occurrence": "S2", "note": "缩写 DFT 保留"},
  {"source_term": "DFT", "target_term": "DFT", "first_occurrence": "S2", "note": "首次出现处为「密度泛函理论（DFT）」"}
]
```

## result.json 输出 schema

```json
{
  "case_id": "<来自 case.json>",
  "status": "success | partial | failed",
  "direction": "en2zh | zh2en",
  "scope": "全文 | 指定章节 | 指定段落",
  "segments": [
    {
      "id": "S1",
      "section": "Abstract",
      "source_page": 1,
      "source_para": 1,
      "source_text": "原文（逐字）",
      "translation": "译文",
      "notes": "译法依据 / 待确认项",
      "seg_status": "ok | uncertain | untranslated"
    }
  ],
  "glossary": [
    {"source_term": "", "target_term": "", "first_occurrence": "", "note": ""}
  ],
  "verification": {
    "completeness": {"source_count": 0, "translated_count": 0, "missing_ids": []},
    "numbers_units": {"checked": true, "mismatches": []},
    "citations": {"checked": true, "mismatches": []},
    "terms": {"checked": true, "inconsistencies": []},
    "negation_hedges": {"checked": true, "issues": []}
  },
  "uncertainty": ["材料缺失/OCR 模糊/术语冲突/无法判断等，逐条列出"],
  "change_records": ["修改差异与原因（如有）"]
}
```

若 `case.json` 的 `output_contract` 定义了额外字段，把它们**原样并入** `result.json` 顶层或按契约指定的位置填写，不得遗漏；不新增契约外的虚构字段，但允许附加 `verification`、`uncertainty` 等可核验信息。

## 异常与边界处理

- **PDF 无文字层 / 扫描模糊**：调用 OCR，逐页标注「OCR」；无法识别的字用 `□` 占位并列入 `uncertainty`，不臆造。
- **公式/表格为图片**：保留原文图片引用路径，标记「公式为图片，未转写」，不伪造 LaTeX。
- **参考文献解析失败**：照录原文字符串，标注「未解析」，不编造条目。
- **术语表内部冲突**：保留两个候选译名并标注「待人工确认」，正文先采用频率更高者，并在 `change_records` 说明。
- **目标语言/文体不明**：默认 `en→zh`、学术正式文体；在 `result.json` 顶部声明该默认值。
- **材料缺失 / 无法读取**：`status=partial` 或 `failed`，写明原因与可人工接管位置；**绝不补造缺失内容**。
- **超长输入**：按第 3 步分批处理，先落盘已完成段落再继续；预算不足时保存 partial 结果而非空手。
- **中英日等混排**：只翻译目标语言外的部分，已为目标语言的内容保留，公式与代码块保留。

## 最小调用示例（示意，非正式案例结果）

**输入**（`/input/case.json` 简写）：

```json
{"case_id": "demo-case", "output_contract": {"required": ["translation", "glossary"]},
 "material": "environment/reference/demo.txt", "direction": "en2zh"}
```

`demo.txt` 内容：

```
S1 (p1) We found that the method may improve accuracy by 12.5%.
S2 (p1) DFT was applied to the system [12].
```

**示意输出**（`result.json` 节选，标注为示例）：

```json
{
  "case_id": "demo-case",
  "status": "success",
  "direction": "en2zh",
  "translation": "我们发现该方法可能将准确率提高 12.5%。",
  "glossary": [{"source_term": "DFT", "target_term": "DFT", "note": "首次出现：密度泛函理论（DFT）"}],
  "segments": [
    {"id": "S1", "source_page": 1, "source_text": "We found that the method may improve accuracy by 12.5%.",
     "translation": "我们发现该方法可能将准确率提高 12.5%。", "seg_status": "ok",
     "notes": "found→发现；may→可能（保留限定强度）；12.5% 保留"}
  ]
}
```

> 以上为**示意**，用来说明接口与格式，不是任何正式案例的答案。

## 依赖与运行

- 核心为提示词工作流，无需第三方包；确定性检查用 Python 3 标准库：`python3 scripts/verify_translation.py --segments /app/work/segments.json --glossary glossary.json --out /app/output/verification.md`。
- PDF 文本提取：优先 `pdftotext`，备选平台 `pdf-text-tool`；扫描件用 `ocr-tool`。
- 说明：所有资源路径相对本 Skill 根目录；提交时随 `SKILL.md` 一并打包。

## 维护与自查

- 每次运行后检查 `result.json` 是否含 `case_id` 与全部契约字段、`status` 是否诚实、`uncertainty` 是否非空（有不确定时）。
- 术语表若跨文档复用，保持 `source_term` 严格区分大小写与连字符；新增术语需补 `first_occurrence` 与 `note`。
- 不把示例输出当作正式结果提交；正式案例由平台提供，本 Skill 不内置任何固定案例答案。
