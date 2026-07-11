# 竞店商品快照外部模块需求清单

## 1. 目标

外部模块必须能够接收一个竞店目标，独立拉取该店铺在某个时点的商品集合，并返回标准化店铺商品快照和明确状态码。

本清单只约束外部采集模块本身，不包含 Java 后端、数据库表结构、前端页面或 Excel 导出实现。

## 2. Must

### 2.1 目标输入能力

- [ ] 支持输入 `platform`，用于声明目标所属平台。
- [ ] 支持输入 `store_id`，当调用方已有平台店铺标识时可直接使用。
- [ ] 支持输入 `store_url`，当调用方只有店铺链接时可解析目标。
- [ ] 支持输入 `captured_at`，用于声明业务侧期望的抓取时间。
- [ ] 支持输入 `limit`，用于限制本次最多返回的商品数量。
- [ ] 支持输入 `trace_id`，用于串联调用方任务、模块日志和返回结果。
- [ ] 至少接受 `store_id` 或 `store_url` 其中一个目标标识。
- [ ] `platform` 不在能力清单内时返回 `UNSUPPORTED_PLATFORM`。
- [ ] `store_url` 格式不合法或不属于目标平台时返回 `INVALID_URL`。

### 2.2 标准化商品输出能力

- [ ] 每个商品必须包含 `product_id`。
- [ ] 每个商品必须包含 `product_name`。
- [ ] 每个商品必须包含 `price.amount` 和 `price.currency`。
- [ ] 每个商品必须包含 `sales`，或可等价表示销量强弱的结构化字段。
- [ ] 每个商品必须包含 `listed_at`，或可推断上新时间的字段。
- [ ] 每个商品必须包含 `product_url`。
- [ ] 商品可选包含 `category`、`image_url`、`stock_status`。
- [ ] 无法解析必填字段时，不得把不完整商品伪装成完整商品；应返回 `PARTIAL_OK` 或 `PARSER_CHANGED`。

### 2.3 可判定状态输出能力

- [ ] 返回体必须包含顶层 `status`。
- [ ] 成功抓取完整或准完整快照时返回 `OK`。
- [ ] 成功抓到部分商品但不完整时返回 `PARTIAL_OK`。
- [ ] 需要登录或授权时返回 `AUTH_REQUIRED`。
- [ ] 被风控、验证码、访问限制阻断时返回 `RISK_BLOCKED`。
- [ ] 店铺不存在、关闭或不可访问时返回 `STORE_UNAVAILABLE`。
- [ ] 店铺可访问但没有商品时返回 `NO_PRODUCTS`。
- [ ] 链接格式错误或平台不支持该链接时返回 `INVALID_URL`。
- [ ] 页面/API 结构变化导致解析器失效时返回 `PARSER_CHANGED`。
- [ ] 上游来源不可用时返回 `SOURCE_UNAVAILABLE`。
- [ ] 触发来源限流时返回 `RATE_LIMITED`。
- [ ] 超过模块超时时间时返回 `TIMEOUT`。
- [ ] 平台不受支持时返回 `UNSUPPORTED_PLATFORM`。
- [ ] 未预期模块异常时返回 `INTERNAL_ERROR`。

### 2.4 快照语义能力

- [ ] 返回体必须包含 `snapshot.captured_at`。
- [ ] 返回体必须包含 `snapshot.store_id` 或可稳定识别店铺的等价字段。
- [ ] 返回体必须包含 `snapshot.store_url`。
- [ ] 返回体必须包含 `snapshot.total_products`，无法精确获得时应明确估算或未知语义。
- [ ] 返回体必须包含 `snapshot.fetched_count`。
- [ ] 返回体必须包含 `snapshot.completeness`，可取 `FULL`、`PARTIAL` 或 `UNKNOWN`。
- [ ] 返回体必须包含 `snapshot.products` 商品列表。
- [ ] 返回体必须包含 `source.platform` 和 `source.source_type`。
- [ ] 返回体必须回传请求中的 `trace_id`。

### 2.5 稳定调用接口

- [ ] 对外正式集成方式为 HTTP 服务。
- [ ] 必须提供 `POST /snapshot/fetch`。
- [ ] 必须提供 `GET /health`。
- [ ] 必须提供 `GET /capabilities`。
- [ ] HTTP wrapper 内部调用 Python SDK core，调用方不依赖 provider 实现细节。
- [ ] HTTP 返回 JSON，字段名与 `interface-protocol.md` 保持一致。

### 2.6 来源与合规边界能力

- [ ] 每个 provider 必须声明 `source_type`。
- [ ] `source_type` 必须取以下值之一：`OFFICIAL_AUTHORIZED_API`、`COMPLIANT_THIRD_PARTY_SOURCE`、`AUTHORIZED_INTERNAL_COLLECTOR`、`MANUAL_IMPORT`。
- [ ] 每个 provider 必须声明 `requires_auth`。
- [ ] 每个 provider 必须声明 `uses_browser`。
- [ ] 每个 provider 必须声明 `risk_block_possible`。
- [ ] 每个 provider 必须声明 `production_scheduling`，用于判断是否适合生产调度。
- [ ] 文档、配置、fixture 不得包含真实店铺链接、账号、Cookie、token、生产 trace、请求响应日志或截图。

## 3. Should

- [ ] 支持 `options.locale` 和 `options.currency`。
- [ ] 支持 `options.ctf_page_card_products` 或 `options.ctf_page_card_file`，用于接收 `boards/ctf-website` 产出的可见商品卡片证据。
- [ ] 支持 `options.require_full_snapshot`，用于声明调用方是否要求完整快照。
- [ ] 商品 `sales` 应同时保留结构化值和 `raw_text`。
- [ ] `listed_at` 应提供 `listed_at_confidence`，可取 `EXACT`、`INFERRED`、`UNKNOWN`。
- [ ] `GET /capabilities` 应声明每个平台支持的字段清单。
- [ ] `GET /health` 应返回模块版本、运行状态和 provider 注册数量。
- [ ] 错误返回应包含 `error.code`、`error.message` 和可选 `error.detail`。

## 4. Optional

- [ ] 支持人工导入型 provider，将 CSV/JSON 转成统一快照。
- [ ] 支持 provider 级别超时、重试和并发限制配置。
- [ ] 支持输出解析置信度，例如商品数量置信度、销量置信度和上新时间置信度。
- [ ] 支持将原始来源元数据以脱敏方式写入调试字段，但不得返回敏感内容。

## 5. 验收标准

- [ ] 六类能力均有实现或明确不支持说明。
- [ ] `POST /snapshot/fetch` 能返回符合协议的快照结构。
- [ ] `GET /health` 能用于运维探活。
- [ ] `GET /capabilities` 能说明支持平台、字段和来源边界。
- [ ] 所有状态码均有可触发的单元测试或契约测试。
- [ ] 所有示例数据均为合成数据。


