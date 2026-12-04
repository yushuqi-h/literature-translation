# literature-translation · 科研文献翻译 Skill

一个可被 Agent 调用的科研文献翻译 Skill：把论文（或摘要/章节/段落）翻译成目标语言，交付**段落级双语对照 + 锁定术语表 + 可回溯译法依据 + 确定性自检报告**。默认英文→中文。

## 解决什么问题

基础 Agent 直接翻译真实论文时常出现：术语全篇漂移、长文跨页漏段、数字单位被顺手改掉、`[12]`/`Fig. 1` 编号错乱、限定词强度（may vs. demonstrate）被偷换。本 Skill 通过「术语锁定 + 分段对照 + 确定性核验」把这些问题变成可检查、可复核的显式步骤。

## 核心方法

| 关注点 | 机制 |
|-|-|
| 术语稳 | 第 2 步抽术语并锁定唯一译名，全篇强制使用；脚本核对同概念译名一致 |
| 段落全 | 第 3 步按语义边界切段、段号与原文一一对应，跨页/跨栏合并并标注；脚本核对无漏段/重段 |
| 关系准 | 第 4 步硬规则：数字单位、公式、引用图表编号、否定限定、逻辑关系逐字保留 |
| 可核验 | 每段译文带回页码·段落·译法依据；不确定处写入 `uncertainty` |

## 目录结构

```
literature-translation/
├── SKILL.md                          # Skill 本体（触发条件、工作流、输出 schema、异常处理）
├── README.md                         # 本说明
├── scripts/verify_translation.py     # 确定性自检脚本（Python 3 标准库）
├── resources/glossary-template.json  # 术语表格式与示例
├── resources/verification-checklist.md # 九项自检清单
└── examples/                         # 最小调用示例（示意，非正式案例）
    ├── example-input.md
    └── example-output.json
```

## 调用方式

Agent 读入 `SKILL.md` 后按六步工作流执行：识别契约 → 提取原文与版面证据 → 建并锁定术语表 → 逐段翻译 → 确定性核验 → 写交付文件。

确定性核验（无需第三方包）：

```bash
python3 scripts/verify_translation.py \
  --segments /app/work/segments.json \
  --glossary glossary.json \
  --out verification.md
```

## 输入 / 输出

- **输入**：`/input/case.json`（含 `case_id`、`output_contract`、材料路径、方向）与 `task.md`；原文材料为 PDF 或纯文本。
- **输出**（写 `/app/output`）：
  - `translation.md` — 可编辑双语对照稿
  - `glossary.json` — 锁定术语表
  - `verification.md` — 自检报告
  - `result.json` — 结构化结果，含 `case_id` 与全部 output_contract 字段

## 适用场景与限制

**适用**：期刊论文、摘要、章节、图注表头的中英互译；需要术语统一、双语对照、译文可复核的场景。

**限制**：语义级正确性（指代消解、逻辑关系、译法是否贴切）仍依赖模型判断，脚本只做确定性项；扫描件模糊、公式为图片等需 OCR 或人工接管，Skill 会如实标注而非猜测。

## 依赖

- 提示词工作流本身无第三方依赖。
- 确定性脚本仅用 Python 3 标准库（`re`、`json`、`argparse`、`collections`、`pathlib`）。
- PDF 文本提取：`pdftotext` 或平台 `pdf-text-tool`；扫描件用 `ocr-tool`。

## 诚实原则

本 Skill 不内置任何正式案例答案，不预生成测评结果；正式案例、白板与评分由平台提供。示例目录内容均为示意。
