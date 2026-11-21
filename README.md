# 独立开发：三阶熔断流水线

**先淘汰 AI、免费替代和分发死穴，再投入取证与开发。** `indie-demand-research` 是面向工具类独立开发、以可持续赚钱为目标的独立中文 Skill，当前版本 **0.5.1**。

## 执行方式

| 阶段 | 做什么 | 什么时候停 |
| --- | --- | --- |
| Gate 1 · 最多 15 分钟 | 三问：非模型交付价值？免买量的自然宿主？免费替代留下迁移缺口？不建 JSON/大表 | 任一不满足就【就地处死】；全部满足则【允许立项】，展示结果后强制等用户确认 |
| Gate 2 · 靶向取证 | 只查影响决定的未知；小批原始用户材料写入 evidence.json | 新致命反例即熔断；证据/预算不足就停，不默认扫几百份材料 |
| Gate 3 · 精算与防守 | 一个单环节切口、卖点引用、迁移理由、Token/重度成本压力、48 小时验证和退出线 | 引用断链、未处理反例、缺成本或亏损不得交付就绪结论 |

“允许立项”只允许申请进一步研究，不等于需求、获客或盈利已成立。未知可以导致本轮不放行，但必须写“无法证明通行”，不能编造成需求不存在。未来 6–12 个月模型升级是压力情景，不是确定路线图。

**新候选即使要求“完整/深入研究”，也不能跳过 Gate 1 的人机断点。** 用户在看到裁决后明确确认该候选，才能启动 Gate 2；沉默和自动继续不算确认。价格/评论等明确专项只做专项，不伪称整条管线通过。

## 两项硬门槛与免费替代

- 纯提示词/API、通用文本或简单汇总而无可证明额外交付价值：淘汰当前切口。复杂格式、本地执行、深集成或受约束的数据交付只有在用户在意、权限与交付可行时才算差异。
- 没有可进入的自然流量宿主、只剩买量：淘汰当前商业切口。宿主必须具体到任务词/页面/社区、进入方式和规则日期；自然流量不等于时间和服务零成本。
- 最强免费方案已足够且无迁移理由：淘汰。真实反例不能删掉来迁就方案。

## 控制 Agent 上下文

不再设 100–200 份材料或竞品配额。默认每批最多 5 条材料、并发最多 3 个只读请求，每批写盘；每项未知两批或连续无新决策信息就停止支路。`checkpoint.md` 至多约 30 行，保存阶段、确认原话/时间、关键 E ID、未决问题、预算和下一步。恢复时读检查点和当前少量证据，避免反复全文重读。

## 安装与调用

整个仓库就是一个 Skill，不依赖其他 Skill 或采集器：

```sh
git clone https://github.com/TaiYang-cs/indie-demand-research.git "$HOME/.codex/skills/indie-demand-research"
```

设置 CODEX_HOME 时使用该目录下的 skills；已有同名安装先检查本地修改。让宿主重新加载后调用：

```text
使用 $indie-demand-research 评估面向自由职业者的票据整理工具。
我一个人维护，目标是桌面端。先做 Gate 1：
检查 AI/免费替代、非模型价值和自然分发入口。
展示裁决后停下，等我决定是否继续。
```

尚无方向时可从挂牌经营线索、平台更新和重复工作流发现少量候选，随后过 Gate 1；挂牌收入不是盈利或可复制性证明。更多示例见 [usage.md](examples/usage.md)。

## evidence.py 现在检查什么

```sh
python scripts/evidence.py evidence.json
python scripts/evidence.py evidence.json --opportunities opportunities.md --strict-warnings --summary check.json
```

跨文档模式会：
- 阻断没有原始用户证据的卖点；厂商、摘要、历史未重查或排除项不能充当支持。
- 已核实解决的旧问题保留作反证，不能再支持当前需求缺口；成功摘要逐项列出卖点对应的原始来源，便于回读。
- 对免费足够却无有来源迁移回应的反例发预警，严格模式下阻断。
- 重算输入/输出/缓存读写、多次调用、客户自付、重度使用、缓存失效、手续费和 CAC 情景。压力贡献为负时拒绝无限订阅，改点数/限量或 BYOK 后也必须重算。

错误退出 1，严格预警退出 2。通过只是引用资格、结构与算式通过；脚本不核实网页、语义、用户确认真实性、未来模型或商业结果，不能保证消除幻觉或盈利。卖点表与成本契约见 [logic-check.md](references/logic-check.md)，使用 [作战卡](templates/opportunity-brief.md)。旧版 JSON 1.0、CSV 和计数命令仍兼容，Gate 1 不要求这些文件。

## 最小交付与工具

Gate 1 只有短卡。确认后的 Gate 2 用 evidence.json + checkpoint.md；Gate 3 增加 opportunities.md + 本次 check.json。不默认交宏观报告、多级编号树或重复日志。

可选研究助手仍可生成搜索矩阵和带来源的 Markdown/HTML 竞品表：

```sh
python scripts/research.py queries --product "票据整理" --audience "自由职业者" --language zh --output output/queries.md
python scripts/research.py compare evidence.json --markdown output/competitors.md --html output/competitors.html
```

生成查询不等于执行检索，表格不会猜价格或自动评级。Python 3.10+，仅标准库；实际搜索由宿主提供，无网络则明确只能分析现有材料。研究授权不自动包含开发、招募、发帖、收费或发布。

## 文件导航

[执行入口](SKILL.md) · [Gate 1](references/quick-check.md) · [AI](references/ai-defensibility.md) · [分发](references/distribution.md) · [Gate 2 与上下文预算](references/research-depth.md) · [Gate 3](references/business.md) · [数据格式](references/output.md) · [研究助手](references/research-tools.md)

采用 [MIT 许可](LICENSE)，来源与归属见 [provenance.md](references/provenance.md)。不提交真实客户材料、凭据、订单或整页采集内容。开发验证：`python -m unittest discover -s tests -v`。

真实案例与修复记录：[OneNote → Obsidian 独立试跑及隔离回放](examples/field-test-onenote-20261121.md)。区分真实 Gate 1 否决、确认断点控制回放和假设成本计算，不将它们合成市场验证。
