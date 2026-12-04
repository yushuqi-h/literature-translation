#!/usr/bin/env python3
"""科研文献翻译自检脚本（仅用 Python 标准库）。

对「源文段 + 译文段 + 术语表」做确定性检查，输出 Markdown 自检报告。
只做可机械判定的项（完整性、数字/单位、引用/图表编号、术语一致、否定/限定词）；
语义项（指代、逻辑关系、译法贴切度）需人工/模型复核，本脚本不越界。

用法:
  python3 verify_translation.py --segments segments.json --glossary glossary.json [--out verification.md]

segments.json : [{"id":"S1","source_text":"...","translation":"..."}, ...]
glossary.json : [{"source_term":"...","target_term":"...","first_occurrence":"...","note":"..."}, ...]
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# 数值/单位相关模式（源文与译文通用：数字、百分号、统计量、常见单位）
NUM_RE = re.compile(
    r"\d+(?:[.,]\d+)*(?:\s*[×xX*]\s*10\^?-?\d+)?"
    r"|(?<!\w)[<>≤≥]?\s*\d+(?:[.,]\d+)*\s*%"
    r"|\d+(?:[.,]\d+)*\s*(?:mg|g|kg|mL|L|μL|mM|μM|nM|M|s|min|h|hr|ms|Hz|kHz|MHz|GHz|V|A|Ω|W|J|K|°C|nm|μm|mm|cm|m|μm|Å|Da|kDa|eV|keV|MeV|GeV|mol|mol/L|M|Pa|bar|psi|a\.u\.)"
)

# 引用 / 图表 / 公式编号
BRACKET_CITE_RE = re.compile(r"\[(?:\d{1,4}(?:[,\-–]\s*\d{1,4})*)+\]")
AUTHOR_YEAR_RE = re.compile(r"\([A-Z][A-Za-z\-' ]+(?:\s+et\s+al\.?)?\s*,?\s*(?:19|20)\d{2}[a-z]?(?:;\s*[^)]*)*\)")
FIG_TAB_EQ_RE = re.compile(r"\b(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Equation|Scheme|Chart)\s*\.?\s*\d+[a-z]?(?:[-,–]\s*\d+[a-z]?)?", re.IGNORECASE)

# 否定与限定词（英文 -> 中文对应，启发式，只做「有无」级提示）
NEG_HEDGE_EN = {
    "not": "不/未", "no": "不/无", "never": "从不", "unlikely": "不太可能",
    "may": "可能/可", "might": "可能", "could": "可能/能够", "possibly": "可能",
    "likely": "可能/很可能", "suggest": "提示/表明", "indicate": "表明/提示",
    "appear": "似乎/看来", "demonstrate": "证明/表明", "prove": "证明",
    "establish": "证实/确立", "although": "尽管", "however": "然而", "whereas": "而/然而",
    "unless": "除非", "provided that": "前提是", "all": "所有", "most": "大多数", "some": "一些", "few": "很少",
}
NEG_HEDGE_ZH = {
    "不": "not/no", "未": "not", "从不": "never", "不太可能": "unlikely",
    "可能": "may/might/could", "能够": "could", "提示": "suggest", "表明": "indicate",
    "似乎": "appear", "证明": "prove/demonstrate", "证实": "establish",
    "尽管": "although", "然而": "however", "而": "whereas", "除非": "unless",
    "前提是": "provided that", "所有": "all", "大多数": "most", "一些": "some", "很少": "few",
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_glossary(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    terms = []
    for item in data:
        if isinstance(item, dict) and item.get("source_term") and item.get("target_term"):
            terms.append({"source": item["source_term"].strip(), "target": item["target_term"].strip()})
    return terms


def extract_numbers(text):
    return [m.group(0).replace(" ", "") for m in NUM_RE.finditer(text)]


def extract_citations(text):
    out = []
    out += [m.group(0) for m in BRACKET_CITE_RE.finditer(text)]
    out += [m.group(0) for m in FIG_TAB_EQ_RE.finditer(text)]
    out += [m.group(0) for m in AUTHOR_YEAR_RE.finditer(text)]
    return out


def multisets_equal(a, b):
    return Counter(a) == Counter(b)


def report_markdown(checks, glossary_len, out_path):
    lines = ["# 译文核验报告", ""]
    lines.append(f"- 术语表条目数：{glossary_len}")
    lines.append("")
    for c in checks:
        lines.append(f"## {c['title']}")
        lines.append(f"- 状态：{'通过' if c['ok'] else '未通过'}")
        for d in c.get("details", []):
            lines.append(f"- {d}")
        lines.append("")
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segments", required=True)
    ap.add_argument("--glossary", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    segs = load_json(args.segments)
    glossary = load_glossary(args.glossary)
    checks = []

    # 1. 完整性
    missing = [s.get("id", "?") for s in segs if not (s.get("translation") or "").strip()]
    dup_ids = [i for i, n in Counter(s.get("id", "") for s in segs).items() if n > 1]
    checks.append({
        "title": "完整性",
        "ok": not missing and not dup_ids,
        "details": (
            [f"缺失译文：{', '.join(missing)}"] if missing else []
        ) + (
            [f"重复段号：{', '.join(dup_ids)}"] if dup_ids else []
        ) + [f"源段数 {len(segs)}，已译段数 {len(segs) - len(missing)}"],
    })

    # 2. 数字/单位
    num_issues = []
    for s in segs:
        src = extract_numbers(s.get("source_text", ""))
        dst = extract_numbers(s.get("translation", ""))
        if not multisets_equal(src, dst):
            num_issues.append(
                f"{s.get('id','?')}: 源 {src} ↔ 译 {dst}"
            )
    checks.append({"title": "数字/单位", "ok": not num_issues, "details": num_issues or ["源文与译文数字/单位集合一致"]})

    # 3. 引用/图表/公式编号
    cite_issues = []
    for s in segs:
        src = extract_citations(s.get("source_text", ""))
        dst = extract_citations(s.get("translation", ""))
        if not multisets_equal(src, dst):
            cite_issues.append(f"{s.get('id','?')}: 源 {src} ↔ 译 {dst}")
    checks.append({"title": "引用/图表/公式编号", "ok": not cite_issues, "details": cite_issues or ["源文与译文编号集合一致"]})

    # 4. 术语一致性
    term_issues = []
    for t in glossary:
        src, tgt = t["source"], t["target"]
        # 源术语出现但译文未出现锁定译名的段（术语保留原文的按一致处理：若 target==source 则跳过）
        if src == tgt:
            continue
        for s in segs:
            st, tt = s.get("source_text", ""), s.get("translation", "")
            if re.search(re.escape(src), st) and not re.search(re.escape(tgt), tt):
                # 允许术语在译文中以原文形式保留的常见情况（缩写）
                term_issues.append(f"{s.get('id','?')}: 「{src}」→「{tgt}」未在译文中出现")
    checks.append({"title": "术语一致性", "ok": not term_issues, "details": term_issues or [f"已核对 {len(glossary)} 条术语"]})

    # 5. 否定/限定词（启发式，只报告有无对应，不判定正误）
    hedge_issues = []
    for s in segs:
        st, tt = s.get("source_text", ""), s.get("translation", "")
        for en, zh in NEG_HEDGE_EN.items():
            if re.search(r"\b" + re.escape(en) + r"\b", st, re.IGNORECASE):
                # 检查译文中是否出现任一中文对应
                candidates = [w for w in zh.split("/") if w and w in tt]
                if not candidates:
                    hedge_issues.append(f"{s.get('id','?')}: 源文「{en}」疑似缺少对应限定/否定表达（需人工复核）")
    checks.append({"title": "否定/限定词（启发式）", "ok": not hedge_issues, "details": hedge_issues or ["未发现明显缺失（语义需人工复核）"]})

    md = report_markdown(checks, len(glossary), args.out)
    print(md)
    sys.exit(0 if all(c["ok"] for c in checks) else 2)


if __name__ == "__main__":
    main()
