# Gate 3 可执行验证卡

候选、人群、付款者、单环节任务与当前 Gate：
Gate 1 裁决、用户确认原话/时间（不由 Agent 伪造）：
核心流程：输入 → 一步关键操作 → 可交付结果；现有项目复用什么：

“卖点”节只放表格，全部对外价值主张在表内；未知设计放假设区。没有适用反例时删除整个“迁移理由”节；有反例却无回应则停止，不能删账本过关，回应不能仅引用反例本身。

## 卖点

| 卖点 ID | 卖点 | 证据 ID |
| --- | --- | --- |
| C1 | 填写一个有用户原始材料支撑的具体改善 | E01 |

## 迁移理由

| 反例 ID | 迁移理由 | 证据 ID |
| --- | --- | --- |
| E02 | 为什么免费替代对该目标场景仍不够，用户为何愿意换 | E03 |

## 单客重度压力测试

下列 null 均是待填项，故模板本身不能通过校验。金额同币种、同收费周期；basis 分别注明假设/实测、来源日期、用量与现金/时间口径。确无计量模型则 models 设 []，并说明其他交付成本。

```unit-economics
{
  "currency": "填写币种",
  "period": "填写一个月/额度包/有界成本覆盖期",
  "billing": "monthly_unlimited",
  "price": null,
  "heavy_tasks": null,
  "payment_fee_rate": null,
  "payment_fixed_fee": null,
  "other_cost_per_task": null,
  "fixed_cost_per_customer": null,
  "acquisition_cost_per_customer": null,
  "basis": "填写用量、费用、获客口径的来源/日期与保守假设；未知不能填零",
  "models": [
    {
      "name": "填写模型和调用类型",
      "calls_per_task": null,
      "input_tokens": null,
      "output_tokens": null,
      "cache_read_tokens": null,
      "cache_write_tokens": null,
      "input_rate": null,
      "output_rate": null,
      "cache_read_rate": null,
      "cache_write_rate": null,
      "payer": "developer",
      "source": "填写定价原文/授权账单/明确的假设",
      "as_of": "YYYY-MM-DD"
    }
  ]
}
```

四类 Token 互斥，input_tokens 仅非缓存输入。费率每百万 Token；calls_per_task 包含多步、重试和额外 Agent。其他成本含工具收费、服务器、支持及退款预留，避免重复扣除。

运行检查后从 check.json 引用本次结果，给出基准、缓存失效、5%/10%手续费、重度压力贡献、扣 CAC 后贡献及盈亏平衡次数。压力为负拒绝无限月费，改点数/限量或 BYOK 后重算；BYOK 仍展示用户模型支出并计入剩余支持成本。不用重抄一个可能与机器块矛盾的数字表。

## 48 小时验证与硬退出线

- 核心切口及明确不做的内容：
- 已查证的自然流量宿主/任务词/发布方式、规则链接/日期：
- 对象、原办法基线、实际任务、拟定价格/权益、可观察的更换/复用/付款行为：
- 48 小时内的具体工作、现金和工时上限；做不完时只验证哪个最大风险：
- 什么结果立即停止（AI/免费替代、渠道、成本或行为），什么结果允许下一笔投入：
- 哪些外部动作已有授权，哪些尚未执行：

## 假设与反对理由

列出未被验证的实现设计、最强反例和剩余风险。技术复杂、隐私/合规宣传和静态检查通过都不自动成为壁垒或市场验证。

## 本次静态检查

`python scripts/evidence.py evidence.json --opportunities opportunities.md --strict-warnings --summary check.json`

填写实际执行时间、退出码和未解决项。未运行、错误或预警均不得标就绪；通过只称“可执行验证卡”，不称“市场已验证/必赚”。契约见 [logic-check.md](../references/logic-check.md)。
