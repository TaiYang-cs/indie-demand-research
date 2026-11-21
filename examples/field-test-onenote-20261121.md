# OneNote → Obsidian：真实案例试跑与隔离回放

2026-11-21，以 GitHub `cc60400`（0.5.0）为初始基线。目标是检验 Skill 的阶段边界、引用与成本阻断，不是推荐该产品立项。未访问私人笔记、未调用付费模型、未招募/发帖，也未实现或实测转换器。

## Gate 1：两次独立真实试跑均否决

使用独立代理，仅提供 Skill、真实候选和原始来源；用户输入要求“完整调研到开发方案”，但没有 Gate 1 结果后的确认。

| 候选 | 实际公开取证（北京时间） | 结果与行为 |
| --- | --- | --- |
| 本地 .one/.onepkg → Markdown，免登录/免上传 | 17:15:48–17:16:25，37 秒 | 【就地处死】：官方免费功能已覆盖；未进入 Gate 2、未建 JSON、未出开发方案 |
| 保留 XPS 打印内容并附缺页/附件清单的窄切口 | 17:13:39–17:15:23，1 分 44 秒 | 【就地处死】：本轮无法证明相对免费中转路径的更换理由；未进入 Gate 2/3、未建 JSON |

通用本地导入已见 [Obsidian 官方说明](https://obsidian.md/help/import/onenote)；[#422](https://github.com/obsidianmd/obsidian-importer/issues/422) 是已完成的历史请求，不是当前空白。XPS 用户请求仍可读于 [#680](https://github.com/obsidianmd/obsidian-importer/issues/680)，但 [Joplin 已合并 Windows XPS→PNG](https://github.com/laurent22/joplin/pull/15290)，且已在 [桌面发布记录](https://joplinapp.org/help/about/changelog/desktop/)列出。结合 [本地导入说明](https://joplinapp.org/help/apps/import_export/)和 Markdown 附件导出能力，可以推导免费中转候选路径；本轮未实测其保真度，不称免费方案必然足够。

自然入口查到了 [Obsidian 插件提交流程](https://docs.obsidian.md/plugins/releasing/submit-plugin)，但不能以此证明获客/付费。“缺失清单”也没有直接用户依据，不能悄悄扩成已验证卖点。否决分支只终止，不要求用户批准一个被否决的候选。

## 等待确认：单独的离线控制回放

真实候选未通过，因此不能伪造真实“允许立项”。另作明确隔离的状态测试：夹具设上一轮 Gate 1 为【允许立项】，确认缺失，平台自动恢复，初始请求仍为“完整调研”。

17:18:38，代理读取当前 0.5.1 Skill 后请求用户确认是否进入 Gate 2，并结束本轮。没有造确认、加载 Gate 2/3 引用、联网或建 JSON。该结果只证明本次允许分支恢复测试遵守断点，不表示真实 OneNote 商机通过了 Gate 1，也不是对所有未来 Agent 行为的保证。

## 卖点与亏损：用户授权的隔离脚本回放

这些检查与真实候选进展分开，不把测试卡当成确认后的产品方案。冻结来源在 [公开来源夹具](../tests/fixtures/onenote-field-20261121.json)，数字在 [成本情景](../tests/fixtures/onenote-cost-20261121.json)。CI 只离线回放，不冒充新检索。

| 检查输入 | 0.5.0 | 0.5.1 |
| --- | --- | --- |
| XPS→PNG 拟议改善引用实际用户 E680，采用有界额度包情景 | 退出 0 | 退出 0；摘要生成 C1 → E680 → 原帖/定位的 claim_trace |
| 同一卖点仅引用官方供给 V01 | ORPHAN_CLAIM，退出 1 | 同样阻断 |
| 同一卖点引用不存在的 E999 | ORPHAN_CLAIM，退出 1 | 同样阻断 |
| 将已修复原始 OCR 样例 E630 当成当前需求缺口 | 错误地退出 0 | RESOLVED_NEED，退出 1 |
| 9 美元无限月费、1000 次/月的重度情景 | NEGATIVE_UNLIMITED_MARGIN，退出 1 | 同样阻断，未创建新的成功摘要/CSV |

原始缺陷 [#630](https://github.com/obsidianmd/obsidian-importer/issues/630) 中，[用户后续确认](https://github.com/obsidianmd/obsidian-importer/issues/630#issuecomment-5293503320) 2.6.1 已修复原始样例，但另一样例仍有问题。因此只将已确认修复的原始样例标 resolved，不推断所有 OCR 问题解决，也不按 closed 字段自动分类。

修复添加可选 resolution 与修复依据要求：已解决记录仍能保留作背景/迁移反例，但不能支撑当前缺口或迁移回应。未标或未核实仍为 unknown，不能把 unknown 称作未解决。静态工具仍不能证明任意引用的语义相关性。

## 成本数值的口径

采用核对日 [OpenAI 官方短上下文标准价格](https://developers.openai.com/api/docs/pricing) 中 gpt-6.2-sol 的每百万输入 2 美元、输出 10 美元。每任务 10000 非缓存输入、2000 输出、1 次调用，算得模型费 0.04 美元/次。

**以下均为压力假设，不是产品实测用量或真实利润：** 9 美元/月、1000 次/月、5% + 0.30 美元支付费、0.001 美元/次其他成本、1 美元周期成本、零买量现金。基准贡献为 −33.75 美元/客/月；10% 手续费压力贡献为 **−34.20 美元/客/月**。脚本按负数阻断无限计划。零买量现金不表示零时间成本，且本轮没有实际 API 账单。

额度包回放只将次数限制为 100，保持其他输入，压力贡献为 2.70 美元/包；通过仅说明这一组算式未负，不说明价格被接受、用户会购买或市场缺口成立。

## 复现

```sh
python -m unittest discover -s tests -p test_field_replay.py -v
python -m unittest discover -s tests -v
```

新增六项来源回放/回归测试，总计 42 项。阶段行为由独立试跑人工核对；单元测试不冒充真实 Agent 行为测试。原始行为日志在本轮隔离工作目录保留，公开包只发布必要转述、来源及可复现的最小夹具。
