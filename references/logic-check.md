# Gate 3 静态契约

命令：`python scripts/evidence.py evidence.json --opportunities opportunities.md --strict-warnings --summary check.json`。旧的仅账本检查/CSV 命令仍兼容；不传 `--opportunities` 只检查账本，不代表 Gate 3 通过。

## 卖点表是唯一价值主张来源

每份卡只对应一个候选，用精确二级标题和表头：

```markdown
## 卖点

| 卖点 ID | 卖点 | 证据 ID |
| --- | --- | --- |
| C1 | 对目标用户的具体改善 | E01, E02 |
```

至少一行，ID 唯一。表格中 `|` 写成 `\|`；ID 栏使用逗号或空白分隔的纯 ID，不放链接/反引号。该节只放这张表，其他正文移到别的章节。脚本拒绝无引用、引用不存在、厂商、排除项、线索、摘要、未重查历史、模拟或假设；所有 ID 都必须是 `included + primary + user_report/observed_behavior`。某行混入一个非法 ID 也阻断。

全部对外卖点都必须入表；其他段落中的新设计只能标为假设。静态检查不能识别任意散文中藏着的价值主张，也不能判定 E01 的语义是否支持 C1，最后仍需人工逐项核对。不能把“字符串匹配通过”称为测谎或杜绝幻觉。

公开反馈也可能已过时。可选 `resolution` 为 `unresolved/resolved/unknown`，省略按 unknown 处理。只有读到修复/任务已解决的实际依据才标 resolved，并在 `counterevidence` 保存范围、版本和原始定位；不能仅看 issue 是否关闭。resolved 记录允许保留入选作反证，但不能支持“当前还有这个缺口”的卖点或迁移回应，脚本发 `RESOLVED_NEED` 阻断；它仍可出现在迁移表的反例栏。unknown 不等于已证实仍未解决。

成功结果的 `business_check.claim_trace` 逐项列卖点、E ID、原始链接、定位、访问时间、来源分类和解决状态，便于人工回读。该映射不证明语义匹配；真实场景的补充请求不能自动扩成用户从未提出的功能。

## 反例必须回应

记录可选 `signals: ["free_alternative_sufficient"]` 明示免费足够的反例；没有标记时脚本会检查 `counterevidence`、`alternative_result` 和 `summary` 中部分中英文短语。启发式检测可能漏报/误报，不替代人工读反例，不自动篡改账本。

有适用反例时，添加：

```markdown
## 迁移理由

| 反例 ID | 迁移理由 | 证据 ID |
| --- | --- | --- |
| E03 | 解释该目标场景仍需迁移的实际原因 | E04 |
```

反例及回应的 ID 都须是有效原始用户材料，回应需有反例本身以外的证据。没有反例可省略整节；不能放空表冒充已处理。未回应发出 `MIGRATION_GAP: 商业逻辑未闭环`，严格模式退出码 2；回应证据不合格则直接错误退出 1。回应文字是否有说服力仍由人判断，不凭一段话自动验证。

## 成本块：一个候选恰好一个

使用 `unit-economics` 围栏中的严格 JSON，字段见 [作战卡模板](../templates/opportunity-brief.md)。不接受重复键、NaN/Infinity、布尔/字符串数值、负数、漏项、未知拼写字段或多个成本块，避免静默覆盖和跳过计算。代码围栏中的假卖点表不会被当成实际声明。

- 顶层数字：`price` 正数；`heavy_tasks` 正整数；`payment_fee_rate` 为 0–1 间的小数且不含 1；`payment_fixed_fee`、`other_cost_per_task`、`fixed_cost_per_customer`、`acquisition_cost_per_customer` 为非负数。未知填 null 会阻断，不能默认为零。
- `currency`、`period`、`basis` 为非空说明。`basis` 分别说明用量、费用、现金/时间口径的来源/日期或保守假设；不自动把假设升为实测。
- `billing` 为 `monthly_unlimited`、`credits`、`byok`、`one_time`。周期必须一致；点数重度任务数是包内可用次数，买断写明成本覆盖期。
- `models` 为模型调用项数组。确实不产生计量模型费用时写 `[]` 并在 basis 说明；本地推理仍需计服务器/设备等成本。
- 每项 `name` 唯一，区分型号/不同调用。`calls_per_task` 为正整数，包括重试/多 Agent 调用。四类 `*_tokens` 为互斥的非负整数：`input_tokens` 仅未缓存输入，另有 `output_tokens`、`cache_read_tokens`、`cache_write_tokens`；对应 `input_rate`、`output_rate`、`cache_read_rate`、`cache_write_rate` 均按每百万 Token 的同币种价格。
- 每项 `payer` 为 `developer` 或 `customer`，客户承担仅允许在 `byok` 模式。`source` 写官方价格链接/授权账单定位，或明确的假设说明；`as_of` 为核对日期，不晚于账本日期。脚本不联网确认价格、计费规则或付款归属。

脚本重算逐任务模型费用、客户自付费用、重度基准贡献、无缓存贡献、5%/10%手续费情景、保守压力贡献、扣所填 CAC 后贡献、$50 CAC 假设情景和压力盈亏平衡任务数。压力取实际/10%中较高手续费、各模型基准/无缓存中较高成本；5%/10%不冒充支付商报价。缓存写和输入互斥，多次缓存刷新和工具费必须计入调用次数/其他成本。

`stress_contribution < 0` 拒绝当前收费计划；无限月费有专门错误 `NEGATIVE_UNLIMITED_MARGIN`，要求改点数/限量或 BYOK 重算。其他计划亏损也不放行；压力贡献小于所填 CAC 时发 `CAC_INVERSION`。0 贡献只是算术未负，不说明可承担固定开销或赚钱。无限实际使用、税负、全部售后和终身利润不由有限情景证明。

校验完成前不写 CSV 或成功摘要；失败不会生成新的成功文件，先前已有的输出不会被自动删除，勿当作本次通过。`--public` 仅辅助筛查私有定位，仍需人工脱敏。输出不含市场评分，也不验证 Gate 1 人机确认的真实性。
