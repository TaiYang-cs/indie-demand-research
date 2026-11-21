# 方法来源与发布说明

本 Skill 将公开调研、用户经历分析和小规模验证，收敛到工具类独立开发的商业判断。说明和本地脚本为本项目编写，没有打包上游采集器或要求用户安装上游项目。

以下参考在 2026-11-15 核对。链接指向可变分支，后续内容可能变化；Stars 不作为方法质量或需求价值的依据。

| 参考项目 | 借鉴什么 | 本 Skill 的取舍 |
| --- | --- | --- |
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill)，尤其 [synthesis.md](https://github.com/mvanhorn/last30days-skill/blob/main/skills/last30days/references/synthesis.md) | 多来源检索、关注近期变化、归纳反复出现的主题 | 保留时间与来源；近期变化和长期痛点分开。互动量只帮助发现材料，不能充当付款证据；不把所有调研限制在 30 天内。 |
| [coreyhaines31/marketingskills 的 customer-research](https://github.com/coreyhaines31/marketingskills/blob/main/skills/customer-research/SKILL.md) | 从用户经历中提取任务、困难、触发原因、现有替代办法 | 保留原始场景与用户用语；不靠固定样本数量自动给结论升级，也不把模拟人物当真实访谈。 |
| [phuryn/pm-skills 的 brainstorm-experiments-new](https://github.com/phuryn/pm-skills/blob/main/pm-product-discovery/skills/brainstorm-experiments-new/SKILL.md) | 先找最可能让项目失败的假设，再用较小投入检验 | 优先真实任务、迁移和实际支付；候补名单、喜欢与实际购买分别记录。只提出实验不等于执行过。 |

2026-11-15 核对时，上述三个文件的 blob SHA 依表格顺序为：

- `9966f7c2f385d62e618c11867d09626c5a59c90a`
- `bc9f4aadd0431da8a718bc3b69c619950949a94b`
- `8c946a51839c85b7ffb666c268ca4b06513166ed`

这些是文件内容标识，不是仓库提交号，不能当成固定提交链接使用。三者核对时均采用 MIT 许可；本仓库保留方法归属，不声称得到上游作者背书。将来若直接复制上游代码或文本，应保留其相应许可和版权声明。

## 市场与定位方法来源

以下原始说明于 2026-11-15 核对，相关问题被整理为适合个人工具开发的流程。只作方法参考，不复制官方画布、模板或课程，不声称官方认证，也不把方法框架当市场事实。

| 来源 | 本项目如何使用 |
| --- | --- |
| [SBA：市场研究与竞争分析](https://www.sba.gov/counseling/plan-your-business/) 的对应章节 | 将需求、地区、替代价格、竞争和进入条件连起来；区分公开资料与直接用户研究 |
| [Harvard Business School：Five Forces](https://www.isc.hbs.edu/strategy/business-strategy/Pages/the-five-forces.aspx) | 检查同类竞争、替代、买方、供应方和新进入者，补上平台/接口依赖与利润约束；不拿框架直接预测产品成功 |
| [Christensen Institute：Jobs to Be Done](https://www.christenseninstitute.org/theory/jobs-to-be-done/) | 按情境和想完成的任务理解选择，而非只照收功能愿望；区分用户表达与研究者推断 |
| [Strategyzer：Value Proposition Canvas](https://www.strategyzer.com/library/the-value-proposition-canvas) | 将目标人群的任务、阻碍、期望结果与拟议价值逐项对应；匹配需要证据和实际验证 |

八类候选入口和制作卡为本项目自行整理，不是上述来源给出的配额或标准。0.5.0 已删除默认广搜数量和 M/T/O/S 编号树，改用决策问题、有界批次及 E 引用；旧方法说明不构成当前执行要求。模板为原创，第三方材料不随 MIT 发布包重新授权。

2026-11-21 补充了 [机会发现](discovery.md) 中的挂牌指标核验说明、平台官方更新入口，以及 [研究助手](research-tools.md) 中的搜索语法官方来源。它们用于核对入口、指标性质和工具语法，不作为具体商机成立的证据。快速排雷的时间预算、AI 同任务检验及冷启动收支检查是本项目的执行设计，不是行业标准、成功率模型或平台背书；实际研究时仍需核对最新来源。

0.5.0 的三阶熔断、Gate 1 人机断点、自然分发硬门槛和静态成本/引用契约是本项目面向个人资源约束的执行选择。模型未来 6–12 个月和 $50 CAC 是风险情景，不是已知事实；5%/10%支付费率不是通用报价。模型/缓存计费的官方入口见 [商业精算](business.md)，脚本不内置实时费率，也不声称静态检查能验证语义或杜绝幻觉。

## 发布材料的范围

安装包以通用研究方法、调用示例、数据格式和工具为内容，不绑定特定产品的开发过程或验证结果。使用示例用于说明任务范围；模拟格式样例必须明确标记并排除出真实证据，不能作为市场或盈利依据。

公开示例只保留必要转述、来源链接和定位信息。不要复制完整帖子、评论库、个人资料、账号凭据或真实订单。公开用户名只在确有定位需要时使用，不记录无关健康、家庭等个人信息。

`--public` 只是辅助筛查，不能替代人工检查。发布前检查研究正文、文件名、路径和压缩包目录；不要把工作区中的产品源码、私人调研和临时网页缓存一起打包。

示例中的“已核实”限于实际读到的材料。网页可能来自搜索缓存；当前标价和功能说明不等于成交、服务可用性或独立实测。资料不足时应公开缺口，而不是提高措辞强度。
