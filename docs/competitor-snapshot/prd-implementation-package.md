# 竞店商品快照外部模块 PRD 实施包

## 1. 背景

竞店分析需要比较“当前店铺商品快照”和“历史店铺商品快照”。因此外部模块不能只返回零散商品明细，也不能只返回成功或失败；它必须提供标准化、可判定、可追踪的店铺商品快照。

本 PRD 只覆盖外部采集模块，不包含 Java 后端、数据库、页面展示或 Excel 导出实现。

## 2. 产品目标

- 提供统一的竞店商品快照采集能力。
- 屏蔽不同平台、不同来源、不同采集方式的差异。
- 为近期上新分析、销量异常分析、数据落库、页面展示和 Excel 导出提供稳定上游数据。
- 让业务系统能根据状态码做明确提示，例如去登录、换店铺、稍后重试或联系维护解析器。

## 3. 非目标

- 不实现 Java 后端查询逻辑。
- 不定义数据库表结构。
- 不实现前端页面。
- 不实现 Excel 导出。
- 不承诺绕过平台风控。
- 不在公开仓库保存真实目标、凭据、日志、截图或生产 trace。

## 4. 使用角色

- 业务调度系统：按店铺目标触发快照抓取任务。
- 业务分析系统：消费标准化快照，进行近期上新和销量异常分析。
- 运维人员：通过 `GET /health` 判断模块是否可用。
- 集成方工程师：通过 `GET /capabilities` 判断平台支持范围和来源边界。
- Provider 开发者：按 SDK core 接口新增平台或来源实现。

## 5. 核心流程

1. 调用方准备 `platform`、`store_id` 或 `store_url`、`captured_at`、`limit`、`trace_id`。
2. 调用方请求 `POST /snapshot/fetch`。
3. HTTP wrapper 校验请求并选择对应 provider。
4. Provider 拉取目标店铺商品数据并标准化为商品列表。
5. SDK core 组装 `source`、`snapshot`、`status` 和 `error`。
6. HTTP wrapper 返回统一 JSON。
7. 调用方根据 `status` 决定后续动作。

## 6. 接口要求

### 6.1 `POST /snapshot/fetch`

输入必须支持：

- `platform`
- `store_id`
- `store_url`
- `captured_at`
- `limit`
- `trace_id`
- `options.ctf_page_card_products`
- `options.ctf_page_card_file`
- `options.require_full_snapshot`
- `options.locale`
- `options.currency`

输出必须支持：

- `status`
- `trace_id`
- `source`
- `snapshot`
- `error`

### 6.2 `GET /health`

用于探活和运维检查，至少返回：

- `status`
- `module`
- `version`
- `provider_count`

### 6.3 `GET /capabilities`

用于声明模块能力，至少返回：

- `module`
- `version`
- `providers`
- `providers[].platform`
- `providers[].source_type`
- `providers[].requires_auth`
- `providers[].uses_browser`
- `providers[].risk_block_possible`
- `providers[].supported_fields`

## 7. 状态码要求

模块必须支持以下状态码：

- `OK`
- `PARTIAL_OK`
- `AUTH_REQUIRED`
- `RISK_BLOCKED`
- `STORE_UNAVAILABLE`
- `NO_PRODUCTS`
- `INVALID_URL`
- `PARSER_CHANGED`
- `SOURCE_UNAVAILABLE`
- `RATE_LIMITED`
- `TIMEOUT`
- `UNSUPPORTED_PLATFORM`
- `INTERNAL_ERROR`

业务语义：

- 调用成功但商品不完整时使用 `PARTIAL_OK`，不得伪装成完整快照。
- 需要登录时使用 `AUTH_REQUIRED`。
- 被访问限制阻断时使用 `RISK_BLOCKED`。
- 解析规则失效时使用 `PARSER_CHANGED`。
- 平台不支持时使用 `UNSUPPORTED_PLATFORM`。

## 8. 快照要求

快照必须表达一次抓取的时点语义：

- 本次抓取时间：`snapshot.captured_at`
- 本次店铺商品总数：`snapshot.total_products`
- 本次抓取商品数：`snapshot.fetched_count`
- 本次商品集合完整度：`snapshot.completeness`
- 数据来源：`source.platform`、`source.source_type`
- 调用追踪：`trace_id`

`snapshot.products` 是本次快照内的商品集合，不是跨时间合并结果。

## 9. 商品标准化要求

每个商品必须具备：

- `product_id`
- `product_name`
- `price.amount`
- `price.currency`
- `sales`
- `listed_at`
- `product_url`

每个商品可选具备：

- `category`
- `image_url`
- `stock_status`

当销量或上新时间只能推断时，必须保留置信度或原始文本，例如 `sales.raw_text`、`sales.strength`、`listed_at_confidence`。

## 10. 来源与合规边界

每个 provider 必须声明：

- `source_type`
- `requires_auth`
- `uses_browser`
- `risk_block_possible`
- `production_scheduling`

`source_type` 可取：

- `OFFICIAL_AUTHORIZED_API`
- `COMPLIANT_THIRD_PARTY_SOURCE`
- `AUTHORIZED_INTERNAL_COLLECTOR`
- `MANUAL_IMPORT`

如果 provider 依赖登录、浏览器或可能被风控，必须在能力声明中明确体现。

## 11. 验收标准

- [ ] 能通过 `GET /health` 获取模块状态。
- [ ] 能通过 `GET /capabilities` 获取 provider 能力声明。
- [ ] 能通过 `POST /snapshot/fetch` 获取统一快照响应。
- [ ] 六类能力均被覆盖：目标输入、商品标准化输出、状态码、快照语义、稳定接口、来源与合规边界。
- [ ] 所有状态码都有明确业务含义。
- [ ] 商品模型满足近期上新和销量异常分析所需字段。
- [ ] 返回结果能表达完整、部分完整和失败场景。
- [ ] 所有示例、fixture 和测试数据均为合成数据。

## 12. 里程碑

### M1 文档与协议冻结

- 完成接口协议、需求清单、技术设计清单和 PRD 实施包。
- 冻结字段名、状态码和三类 HTTP 端点。

### M2 SDK Core 骨架

- 实现统一模型、状态码枚举、provider 抽象和 provider 注册表。
- 使用合成 provider 完成契约测试。

### M3 HTTP Wrapper 骨架

- 实现 `POST /snapshot/fetch`、`GET /health`、`GET /capabilities`。
- 使用合成 provider 完成端到端接口测试。

### M4 首个平台 Provider

- 接入一个已授权来源或人工导入来源。
- 输出符合统一快照协议。

## 13. 交付清单

- [ ] 接口协议文档：`interface-protocol.md`
- [ ] 需求清单：`requirements-checklist.md`
- [ ] 技术设计清单：`technical-design-checklist.md`
- [ ] PRD 实施包：`prd-implementation-package.md`
- [ ] SDK core 代码与测试
- [ ] HTTP wrapper 代码与测试
- [ ] 合成 fixture
- [ ] 无凭据示例配置
