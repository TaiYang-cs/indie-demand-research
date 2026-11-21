# 本地研究助手

Python 3.10+，仅标准库，无需账号、密钥或爬虫。Gate 1 不要求脚本；Gate 2/3 经用户确认后按需用工具。`evidence.py` 保留账本检查/CSV/统计，并在 `--opportunities` 模式执行 [跨文档静态检查与精算](logic-check.md)。`research.py` 生成可选查询/竞品表；不联网，不自动评级，不为填表扩大调研。

## 生成复合搜索矩阵

```sh
python scripts/research.py queries --product "票据整理" --audience "自由职业者" --language zh --output output/queries.md
python scripts/research.py queries --product "invoice organizer" --audience "freelancer" --language en --since 2026-01-01 --output output/queries-en.md
```

输出覆盖任务困难、替代/迁移、付款/退款、反例/修复和分发线索，每项包含：

- Google 普通搜索和 `site:reddit.com` 索引查询。
- Reddit 原生布尔查询、GitHub Issues 查询、X 原生查询及可打开的链接。

`--language` 只决定线索词，不识别所在地，也不自动翻译输入。引号搜索无结果时放宽词语，补用户俗称、具体产品名和当地语言。GitHub Issues 主要覆盖技术用户，不能替代普通用户研究；分发线索查询只用于找入口，发布规则还需单独核对。

`--since` 对 Google 使用 `after:`、GitHub 使用 `updated:>=`、X 使用 `since:`；Reddit 不伪造绝对日期语法，改用页面时间筛选。三种日期分别涉及网页更新、议题活动和发帖时间，均需回查原文。语法依据：[Google](https://support.google.com/websearch/answer/2466433?hl=en)、[Reddit](https://support.reddithelp.com/hc/en-us/articles/19696541895316-Available-search-features)、[GitHub](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests)、[X](https://help.x.com/en/using-x/advanced-xpro-features)。平台语法、登录和索引覆盖可能变化，生成链接不保证有结果。

生成文件明确标注未执行，不自动写入 `evidence.json.searches`。真正使用后再记录实际查询、访问方式、日期及结果；不要将 25 条计划算成 25 次检索。

## 从证据导出竞品价格与功能矩阵

在自己的 JSON 1.0 账本中按需添加顶层 `competitors`，一行对应一个产品/方案；不必为不参与比较的证据补这些字段。示意片段（`E01/E02` 必须替换成自己账本中真实存在的来源）：

```json
{
  "competitors": [
    {
      "name": "候选产品 A",
      "plan": "Pro / 目标地区",
      "price": {"value": "USD 9/月，按月付；核对日期见 E01", "evidence_ids": ["E01"]},
      "free_boundary": {"value": "免费版每月 10 次，导出另收费", "evidence_ids": ["E01"]},
      "features": {
        "CSV 导出": {"value": "官网称 Pro 可导出；尚未实测", "evidence_ids": ["E02"]},
        "离线": null
      }
    }
  ]
}
```

`price`、`free_boundary` 是必需键；未知值写 `null`。已知单元格使用 `value`（非空转述）及 `evidence_ids`（非空证据 ID 列表）。`features` 可省略或为功能名到单元格的对象；各行未填写的功能同样显示未知，不显示“不支持”。产品与方案不可重复，多个套餐/地区需分别命名。每格只放其引用实际支持的事实，来源冲突并列写出。

引用必须指向 `records` 中 `included`、`primary` 的材料，排除摘要、历史未重查、排除项、线索、模拟与猜测。原始来源的 `vendor_claim`、`user_report`、`observed_behavior` 标签、日期、定位及限制在附录保留。校验只能证明引用存在，不能证明该来源实际支持这项价格或功能，交付前仍需核对。

```sh
python scripts/research.py compare evidence.json --markdown output/competitors.md --html output/competitors.html
python scripts/research.py compare public-evidence.json --markdown output/public-matrix.md --public
```

输出独立 HTML 与 Markdown，展示价格阶梯、免费边界和功能差异，按输入顺序组织产品/套餐，不自动进行跨币种、地区、促销或周期的价格排序。`price.value` 写全币种、金额、周期、地区和限制；核对日期保存在引用中。源证据若只是官网宣称，不能改成已实测能力。

矩阵不从 `summary` 自由文本猜测价格，也不调用模型自动补格、换汇、建议定价或制造胜负分数。输入和输出路径必须不同；校验失败不会生成矩阵。HTML 转义文本且不加载远程脚本；`--public` 只做私有定位辅助筛查，不能代替人工脱敏检查。旧的格式样例没有真实竞品事实，因此不能直接用来导出一张有事实内容的对比表。
