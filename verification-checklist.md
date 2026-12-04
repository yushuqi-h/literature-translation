# 译文核验清单（翻译完成后逐项自检）

> 本文是 SKILL.md 第 5 步的展开清单，供 Agent 与人工复核对照。确定性项交给
> `scripts/verify_translation.py`，语义项由模型逐段回读确认。

## 一、完整性（段落全）

- [ ] 每个源段号都有译文，无漏段。
- [ ] 段号无重复、无串位；译文顺序与源文一致。
- [ ] 跨页、跨栏、跨章节段落已合并为同一单元并标注「跨页 pX–pY」。
- [ ] 图题、表题、表头、公式编号、脚注未被遗漏（属于正文的图注/表头需翻译，参考文献可照录）。
- [ ] 页眉页脚已剔除或单独标注，未混入正文。

## 二、数字与单位（关系准）

- [ ] 数值、小数、百分号、科学计数法逐字保留，未四舍五入/换算。
- [ ] 单位（mg/kg、μM、°C、eV、Å 等）原样保留。
- [ ] 统计量（p < 0.05、n = 12、95% CI）与范围符号（<、≤、±、–）保留。

## 三、引用与指向（关系准）

- [ ] `[n]`、`[n,m]`、`[n–m]` 编号不重排、不增删。
- [ ] `(Author, Year)`、`Fig. 1`、`Table 2`、`Eq. (3)` 保留编号与指向。
- [ ] 图表/公式编号在源文与译文中出现集合一致。

## 四、公式与符号（关系准）

- [ ] LaTeX 公式、`$...$` 内联公式逐字保留。
- [ ] 希腊字母、上下标、化学式、特殊符号不失真。
- [ ] 公式为图片时标注「公式为图片，未转写」，不伪造 LaTeX。

## 五、否定与限定（关系准）

- [ ] `not/no/never` 等否定未被遗漏。
- [ ] `may/might/could/possibly/likely` 等限定强度保留（可能≠证明）。
- [ ] `suggest/indicate/appear`（弱）与 `demonstrate/prove/establish`（强）未被混淆。
- [ ] `although/however/whereas`（让步）、`because/thus/therefore`（因果）、`if/unless`（条件）关系保持。
- [ ] `all/most/some/few`（量词范围）保持原文强度。

## 六、指代（关系准）

- [ ] 代词（it/this/these/the former/the latter）落到明确对象。
- [ ] 必要时补出指代对象，但不新增原文没有的事实。

## 七、术语一致（术语稳）

- [ ] 术语表已建立并锁定，同概念全篇同一译名。
- [ ] 标题、摘要、正文、图注、结论中的译名完全一致。
- [ ] 缩写首次出现「全称（缩写）」给出译文，之后只写缩写。
- [ ] 术语表内部无冲突；有冲突的已标注「待人工确认」。

## 八、可核验（可核验）

- [ ] 每段译文可指回源文页码、段落、句子。
- [ ] 译法依据（术语选择、歧义处理）有 notes 说明。
- [ ] 不确定处写入 `uncertainty`，未含糊带过。
- [ ] `status` 诚实（success / partial / failed），partial 标注边界。

## 九、交付文件

- [ ] `/app/output/translation.md`（双语对照稿）
- [ ] `/app/output/glossary.json`（术语表）
- [ ] `/app/output/verification.md`（自检报告）
- [ ] `/app/output/result.json`（含 `case_id` 与全部 output_contract 字段）
