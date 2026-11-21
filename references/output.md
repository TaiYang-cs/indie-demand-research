# 交付和证据文件

正文用自然语言回答当前决定，再给必要表格。完整调研必须包含下面的实质内容；可按叙述需要合并，不强制每项单设标题。窄任务按用户要求缩减。不能用一段笼统“市场很大、竞争激烈”替代比较。

**先区分层级。** 快速排雷只交付 [一页卡](../templates/quick-check.md) 及来源链接/定位/日期，不要求 JSON、CSV、日志、M/T/O/E/S 或脚本。机会发现先交候选表，再筛选。以下完整报告和 JSON 约定适用于深度建档；不得因格式要求强迫用户把一个初筛做成尽调。

## 完整报告需要回答什么

| 内容 | 必须说清的事 |
| --- | --- |
| 当前决定与研究范围 | 值得优先验证、还需补查或暂缓；具体人群、任务、地区、设备及时间范围 |
| 市场现状 | 按人群/任务整理需求、供给、收费、变化、分发与供应依赖；每项判断 M 有来源、解释和限制，规模/增长未知不填数字 |
| 代表竞品与替代方案 | 可找到的具体产品/项目和通用办法；能力、免费边界与价格、优势、不满/修复、维护迹象；解释为什么纳入 |
| 真实需求与反例 | 实际场景、后果、现有办法为何不够；满意用户及不愿更换的原因；已有项目的实现状态 |
| 竞争与商业条件 | 同类供给、免费压力、更换成本、细分缺口、触达难度、持续服务成本；付费证据性质及可迁移范围 |
| AI 与平台替代 | 当前原生同任务测试/未测试项、额外价值证据、供应依赖、风险及复查触发；未来情景不冒充事实 |
| 冷启动分发与收支 | 具体宿主/关键词/发布规则、观察/可进入/已验证层级、成本依据、单客贡献与可承担 CAC、优先验证或暂缓条件 |
| 定位比较与证据匹配 | 横向、垂直、单环节路线为何适合或不适合；候选 O 对应市场判断 M、场景 T、用户 E、竞品及反例，缺少对应则保留假设 |
| 制作与下一项验证 | 优先候选的使用流程、首版范围、复用能力、数据与技术选择、开发次序、成本和触达；明确如何观察价值、更换和付款 |
| 检索覆盖与限制 | 四类证据问题和相关八种来源的实际覆盖、候选/深读/入选/去重数量、样本集中性、访问失败及其对定位判断的影响 |

竞争判断必须落在具体人群与任务上，并引用依据。付费自述、竞品标价和自己的交易不能合成一个“付费人数”。离线复盘写历史材料能够说明什么，不称为当前市场已验证。

## 表格与来源怎么组织

竞品主表可用“产品/类型与链接｜任务/平台｜免费边界与价格｜优势/不足｜证据及日期”。复杂资料放短注释或附表，避免塞进一张无法阅读的大表。维护、迁移、触达等信息也要有位置，未知明确写出。只有经过核实的能力才能按事实描述；官网宣称和用户自述分别标注。

每个外部关键事实有来源 ID；同一官网不自动证明所有价格、用户体验和经营判断。用户痛点和官方供给使用现有 `records`，按 `observation` 区分，不为官方资料补造痛点。行业统计、平台规则等背景资料在 `research-log.md` 单列 S 编号，保存 URL、发布者、原始日期/访问日期、定位、统计口径或规则适用范围、转述、限制及事实/自述性质；不要硬塞成用户经历。市场 M 可引用 E 或 S，用户需求匹配必须引用实际用户 E。

覆盖表使用“类别｜平台及访问方式｜选择理由/查询｜状态｜发现/缺口影响”。同平台可以汇总展示，但实际查询保留在 `searches`；重要未查渠道用 `not_run` 加理由。不得把候选渠道表直接复制成已检索清单。

## 完整调研的交付文件

- `report.md`：上述完整分析；每条关键判断引用证据 ID 和原始链接。只完成部分覆盖时在开头说明。
- `evidence.json`：研究范围、实际检索记录、入选证据、待核实线索和排除原因。
- `evidence.csv`：从 JSON 导出，便于人工筛选；JSON 为主数据，不双向编辑。
- `research-log.md`：范围与初始工作量、覆盖表、候选产品长名单及筛选理由、分批新增/反例、实际数量、背景来源 S、缺口与停止理由。已有统计不得靠估算填满。
- `opportunities.md`：路线比较、市场 M → 场景 T → 用户 E → 定位 O 的对应表、优先候选的完整 [制作卡](../templates/opportunity-brief.md)。无充分依据就交付待补证据卡，不强行写成可开发方案。

脚本可另生成 `summary.json`。它只统计 `evidence.json`，不统计 S 背景资料、候选页面或产品名单。不要把“条数统计”叫市场规模或人数；主体 ID 只表示当前记录中可辨识的来源身份。主题 T 与候选 O 只是分析索引，不是新证据。

报告保持易读，正文先说市场判断、优先定位及原因；大量竞品明细、用户材料与日志放附件。目标数量和实际数量分开。没有完成既定广搜覆盖时，开头说明是部分结果，不能把填好了报告格式当作已完成调查。

## JSON 1.0 格式

顶层字段：`schema_version` = `1.0`、`run_id`、`as_of`（YYYY-MM-DD）、`product`、`audience`、`mode`（live/mixed/offline）、`scope`、`searches`、`records`。

可选顶层 `competitors` 用于自动输出价格与功能矩阵，单元格引用现有证据，格式与命令见 [研究助手](research-tools.md)。不使用矩阵时不必填写；原有 JSON 1.0 和 `evidence.py` 命令保持兼容，引用不会增加证据计数。

每条 `searches`：`channel`、`query`、`searched_at`、`status`（read/partial/blocked/no_results/not_run）、`note`。离线模式不能记联网执行。记录实际来源健康情况，不把未尝试列为失败。

每条 `records` 使用以下字段，字符串未知为 null；不为通过校验补编内容：

| 字段 | 格式与用途 |
| --- | --- |
| id | 唯一证据编号，如 E01 |
| source | HTTP(S) 原始链接；授权私有材料可用 `material:文件名#定位` |
| locator | 评论者的来源内位置、日期、标题或原文短摘，用于在同页多条评论中定位 |
| channel / language | 实际渠道、内容语言；未知语言为 null |
| published_at / date_note | 完整日期或 null；仅有月日时原样写 date_note |
| accessed_at | 实际阅读/导入日期；历史导入在 access 字段体现，不能冒充本轮读原文 |
| access | primary 原始材料 / snippet 摘要 / prior_record 历史转述 |
| origin | fresh 本轮首次找到 / rechecked 本轮复查 / historical 未重查历史材料 |
| group_id / subject_id | 同一讨论或事件的标识；可辨识匿名主体 ID 或 null |
| observation | user_report / vendor_claim / observed_behavior / analyst_hypothesis / synthetic |
| status / reason | included/lead/excluded；为何入选、待核实或排除 |
| summary | 简短转述，不存整篇帖子 |
| job / pain / consequence | 实际任务、问题及后果，缺失为 null |
| alternative / alternative_result | 当前办法、使用结果，未知为 null |
| payment | kind、target、details、verification 四字段，见下文 |
| counterevidence / limitation | 反例或限定；不知道的部分明确写出 |

`payment.kind` 见 evidence.md；`target` = none/own_product/alternative。非 none 类型必须有对象和 details。`verification` 仅用于经授权核验的交易记录定位；其他类型为 null。`verified_*` 必须是 `observed_behavior` 且实际读了原始核验材料；缺条件时不能升级。`none` 仍可在详情写“只提到免费试用”。

`snippet` 不进入入选证据；假设和模拟不进入入选真实证据。未重查的历史转述可作为背景入选，但报告需单列；脚本统计不把它算本轮原始阅读。重复事件在 reason 中说明并设 excluded，保留来源而不重复统计。

## 本地检查与导出

Python 3.10+，只使用标准库：

```sh
python scripts/evidence.py examples/evidence-format.json --public
python scripts/evidence.py evidence.json --csv output/evidence.csv --summary output/summary.json
python -m unittest discover -s tests -v
```

[格式样例](../examples/evidence-format.json)仅演示字段，模拟记录使用 `observation: synthetic`、`status: excluded`，不计入真实证据。实际研究使用自己的 `evidence.json`，不要沿用样例的日期、链接或内容。

`--public` 拒绝私有材料定位，仍需人工检查正文和公开数据是否含个人信息。CSV 做公式前缀防护，但导出不代表事实核验完成。脚本只校验台账结构与分类冲突，不检查搜索覆盖、S 背景材料、市场分析、定位或制作卡。交付前人工沿着每个优先 O 反查 M/T/E/S 的有效引用、原始范围和反例，区分用户要求与实现假设。发布只保留必要转述与公开定位，不包含账号凭据、订单原文或工作区绝对路径。

搜索矩阵与竞品 Markdown/HTML 可由 `scripts/research.py` 生成，见 [研究助手](research-tools.md)。搜索尚未执行时不能写入已执行统计；竞品输出只展示录入内容和来源，不自动推测价格、核实网页或计算机会得分。
