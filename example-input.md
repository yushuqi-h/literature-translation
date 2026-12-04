# 最小调用示例（示意，非正式案例）

> 本示例仅用于说明接口与完整流程，**不是任何正式案例的答案**，正式案例由平台提供。

## 输入

`/input/case.json`（简写）：

```json
{
  "case_id": "demo-case",
  "output_contract": {"required": ["translation", "glossary"]},
  "material": "environment/reference/demo.txt",
  "direction": "en2zh"
}
```

`environment/reference/demo.txt`：

```text
S1 (p1, Abstract) We found that the method may improve accuracy by 12.5%.
S2 (p1, Methods) Density functional theory (DFT) was applied to the system [12].
```

## 调用方式

1. 读 `case.json` 与 `task.md`，确认范围、方向、输出契约。
2. 提取原文并记录页码/段落证据。
3. 建立术语表：`density functional theory → 密度泛函理论（缩写 DFT 保留）`。
4. 逐段翻译（保留 12.5%、[12]、限定词 may）。
5. 用 `scripts/verify_translation.py` 自检。
6. 写 `/app/output/{translation.md, glossary.json, verification.md, result.json}`。

## 示意输出（`result.json` 节选）

见同目录 `example-output.json`。
