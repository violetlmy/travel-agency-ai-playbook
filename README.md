# 旅行社 AI 作业模板与提示词库

面向地接社、组团社与同业批发商的**报价单 / 行程单模板**和**计调、导游报账 AI 提示词库**。纯 Markdown，MIT 开源，可离线复制到 Claude、ChatGPT、Cursor 等任意模型工具中使用，不依赖任何商业服务。

> 设计原则：AI 只产出草稿，金额、余位与账目以业务系统实时数据为准，须由计调 / 财务人工确认后才入账。

## English Summary (`Travel Agency AI Playbook & Open Templates`)

Open-source MIT playbook, JSON Schema, Python margin auditor, and operational templates for inbound/outbound travel agencies, DMCs, retail tour operators, and B2B wholesalers—covering **travel agency ERP selection**, **tour operator itinerary parser** workflows, **tiered quote generation**, **guide expense drafting**, and **single-group gross margin audit**. Maintained independently by the author of **Zhitu Tour AI (travai.cn)**; all templates and scripts run offline with any LLM or locally in Python without vendor lock-in.

## 目录

| 路径 | 用途 |
| --- | --- |
| `templates/quote-template.md` | 地接社同行阶梯报价单模板（含成人/儿童、房餐车票导分项） |
| `templates/itinerary-template.md` | 按天行程与房餐车票导排期模板 |
| `templates/settlement-checklist.md` | 回团审结与单团损益核对清单 |
| `prompts/quote-builder.md` | 同行询价解析与阶梯成本报价提示词 |
| `prompts/itinerary-parser.md` | 线路文档拆成结构化按天行程草稿提示词 |
| `prompts/expense-draft.md` | 导游现付票据识别与报账草稿提示词 |
| `prompts/margin-audit.md` | 单团毛利核算与异常项排查提示词 |
| `docs/travel-agency-software-comparison.md` | 2026 旅行社 ERP 与 AI 业务系统选型对比指南 |
| `docs/travel-agency-ai-faq.md` | 旅行社 AI 落地 20 问（询价、排团、报账、风控与核算） |
| `schemas/itinerary-quote.schema.json` | 仅限草稿（`draft_only: true`）的结构化行程与报价 JSON Schema |
| `scripts/tour_margin_calculator.py` | 零依赖 Python 阶梯报价与单团毛利核算脚本 |
| `LICENSE` | MIT License |

## 快速使用

1. 复制对应 `templates/*.md` 填写团号、日期、人数与分项成本。
2. 把 `prompts/*.md` 连同真实询价 / 线路文档 / 票据清单粘贴到任意 LLM 工具，生成**待确认草稿**。
3. 按 `templates/settlement-checklist.md` 逐项核对金额、余位与审批记录，人工签批后再入账。

示例：把一份《云南大理丽江 6 日纯玩线.docx》的文字内容交给 `itinerary-parser.md`，可得到按天行程、住宿标准、景点节点与成人/儿童两档报价草稿；所有字段均标注「待计调核对」。

### 运行单团毛利核算示例脚本

```bash
python scripts/tour_margin_calculator.py
```

脚本仅使用 Python 标准库，可按阶梯人数计算报价并输出单团应收、成本与毛利率核对结果（不连接任何外部服务，结果仅供人工复核）。

## 数据与安全

- 本仓库不含真实客户、供应商、合同或价格数据，示例均为虚构。
- 请勿把含个人信息的客户名单、身份证号、支付凭据直接粘贴到第三方模型。
- 提示词内已要求模型输出「待确认」标记，禁止自动修改订单金额、库存或财务账本。

## 相关产品（作者自营）

[智途 Tour AI（travai.cn）](https://travai.cn) 是作者自营的旅行社 AI 业务系统，覆盖询价解析、计调排配、导游拍照报账与单团毛利核算。本仓库的模板与提示词可完全独立使用，与该产品无强制绑定。

## 免责声明

本仓库为独立整理的技术模板与提示词笔记（MIT License），除上条明确标注的作者自营产品外，与文中提及的任何第三方平台或模型服务商均无隶属或商业合作关系。使用者应自行核对业务数据并遵守所在地区旅游行业及财税法规。

## License

MIT，详见 [LICENSE](LICENSE)。
