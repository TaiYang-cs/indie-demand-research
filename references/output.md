# 分阶段交付与证据格式

默认只生成当前阶段所需文件。Gate 1 只有 [短排雷卡](../templates/quick-check.md)，不建 JSON；【允许立项】后必须停下等用户对该候选确认。专项任务不强制进入流水线。

## Gate 2 / Gate 3 的最小文件

| 文件 | 唯一职责 |
| --- | --- |
| `evidence.json` | 原始证据、实际查询、入选/线索/排除及去重关系的主数据 |
| `checkpoint.md` | 至多约 30 行的阶段、确认原话/时间、未决问题、关键 ID、下一步和剩余预算 |
| `opportunities.md` | Gate 3 的一个切口、卖点表、迁移表、成本块、48 小时验证与退出线 |
| `check.json` | 脚本本次成功输出的计数与成本算式；不是市场认证 |

不默认交宏观报告、完整覆盖日志、多级 M/T/O/S 树、CSV 或竞品大表。需要共享/筛选时可导出 CSV，JSON 仍为主数据。背景规则、官方价格可保留为厂商类 E 记录及来源注记，但不能作为用户卖点支持。

## JSON 1.0 保持兼容

顶层为 `schema_version: "1.0"`、`run_id`、`as_of`（YYYY-MM-DD）、`product`、`audience`、`mode`（live/mixed/offline）、`scope`、`searches`、`records`。未知不补造。可选 `competitors` 供 [竞品工具](research-tools.md) 使用，不要求填。

每条 `searches`：`channel`、`query`、`searched_at`、`status`（read/partial/blocked/no_results/not_run）、`note`。只记录真正执行的搜索，离线模式不能声称联网；生成搜索矩阵不算执行。

每条 records：

| 字段 | 含义 |
| --- | --- |
| id | 稳定、唯一的 E ID |
| source / locator | HTTP(S) 原始链接及页内定位；授权私有材料可用 `material:文件#定位` |
| channel / language | 实际渠道、内容语言，未知语言为 null |
| published_at / date_note | 完整日期或 null；未知时 date_note 说明已有原标签，不补年 |
| accessed_at | 实际阅读/导入日期 |
| access / origin | primary/snippet/prior_record；fresh/rechecked/historical，历史与 prior_record 对应 |
| group_id / subject_id | 讨论/事件及匿名主体 ID；主体未知为 null |
| observation | user_report/vendor_claim/observed_behavior/analyst_hypothesis/synthetic |
| status / reason | included/lead/excluded 及原因 |
| summary | 必要短转述，不存整页 |
| job / pain / consequence | 实际任务、问题、后果，未知为 null |
| alternative / alternative_result | 现有办法及结果，未知为 null |
| payment | kind、target、details、verification，见下文 |
| counterevidence / limitation | 反例和限制；counterevidence 可为 null，limitation 需说明范围 |
| signals（可选） | [] 或 ["free_alternative_sufficient"]，显式标记免费替代够用 |
| resolution（可选） | unresolved/resolved/unknown；缺失视为 unknown；resolved 须在 counterevidence 保留修复依据及适用范围，禁止当当前缺口的卖点依据 |

可空字符串字段仍须用 null 显式表示未知。payment.kind 仅按实际材料选择，[evidence.md](evidence.md) 保留旧版定义供查阅，不要求每轮搜全所有支付类型。target = none/own_product/alternative。非 none 的金额信号要有 target 和 details；verification 仅经授权核验的交易使用。`verified_*` 必须是 observed_behavior、primary 且有核验定位，脚本不证明交易真实。厂商收入自述不能填成用户核验交易。

账本可保留 lead、excluded、厂商和历史背景；Gate 3 卖点只允许 included + primary + user_report/observed_behavior。假设、模拟不进入入选真实证据；同事件重复材料保留排除原因而不重复算支持。

## 命令与出口

```sh
python scripts/evidence.py evidence.json
python scripts/evidence.py evidence.json --opportunities opportunities.md --strict-warnings --summary check.json
python scripts/evidence.py evidence.json --csv evidence.csv
```

第一条仅完成账本检查，不代表 Gate 3。跨文档格式见 [logic-check.md](logic-check.md)。错误码 1、严格预警码 2 都阻断就绪交付；检查失败不写新的成功输出，已有旧文件不会自动删除。输入、卡片和输出路径必须不同。

`--public` 只辅助查私有定位，发布前仍需脱敏审查，不公开凭据、订单、无关个人信息或工作区路径。[格式样例](../examples/evidence-format.json)全部是排除的模拟内容，不能拿来支持真实卖点。脚本只检查来源资格、可识别的结构性断链和算式，不核对网页、语义或真实商业结果。
