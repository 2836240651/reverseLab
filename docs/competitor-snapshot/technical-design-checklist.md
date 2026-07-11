# 竞店商品快照外部模块技术设计清单

## 1. 设计目标

模块采用 Python SDK core + HTTP wrapper 两层结构。SDK core 负责 provider 抽象、统一模型、状态码和字段标准化；HTTP wrapper 负责对外暴露稳定接口。

Java 后端或其他调用方只依赖 HTTP 协议，不依赖具体 provider 的实现方式。

## 2. 架构清单

### 2.1 Python SDK Core

- [ ] 定义 `SnapshotProvider` 抽象接口。
- [ ] 定义统一请求模型 `SnapshotFetchRequest`。
- [ ] 定义统一响应模型 `SnapshotFetchResponse`。
- [ ] 定义商品模型 `ProductItem`。
- [ ] 定义来源能力模型 `ProviderCapabilities`。
- [ ] 定义状态码枚举 `SnapshotStatus`。
- [ ] 定义 provider 注册表，按 `platform` 路由到对应 provider。
- [ ] SDK core 不直接暴露 HTTP 框架类型。

建议接口形态：

```python
class SnapshotProvider:
    platform: str

    def capabilities(self) -> ProviderCapabilities:
        ...

    def fetch_snapshot(self, request: SnapshotFetchRequest) -> SnapshotFetchResponse:
        ...
```

### 2.2 HTTP Wrapper

- [ ] `POST /snapshot/fetch` 将 JSON 请求转换为 `SnapshotFetchRequest`。
- [ ] `POST /snapshot/fetch` 根据 `platform` 选择 provider。
- [ ] `POST /snapshot/fetch` 将 SDK 响应转换为协议 JSON。
- [ ] `GET /health` 返回服务运行状态。
- [ ] `GET /capabilities` 聚合所有 provider 的能力声明。
- [ ] HTTP 层不得把 provider 内部异常直接暴露给调用方。

### 2.3 统一模型

- [ ] `SnapshotFetchRequest` 包含 `platform`、`store_id`、`store_url`、`captured_at`、`limit`、`trace_id`、`options`。
- [ ] `SnapshotFetchResponse` 包含 `status`、`trace_id`、`source`、`snapshot`、`error`。
- [ ] `snapshot` 包含 `captured_at`、`store_id`、`store_url`、`total_products`、`fetched_count`、`completeness`、`products`。
- [ ] `ProductItem` 包含 `product_id`、`product_name`、`price`、`sales`、`listed_at`、`listed_at_confidence`、`product_url`。
- [ ] `ProductItem` 可选包含 `category`、`image_url`、`stock_status`。
- [ ] `price.amount` 使用数字类型，`price.currency` 使用 ISO 风格货币代码。
- [ ] `sales.value` 可为空，`sales.strength` 可用于表达销量强弱。

### 2.4 状态码枚举

- [ ] `OK`
- [ ] `PARTIAL_OK`
- [ ] `AUTH_REQUIRED`
- [ ] `RISK_BLOCKED`
- [ ] `STORE_UNAVAILABLE`
- [ ] `NO_PRODUCTS`
- [ ] `INVALID_URL`
- [ ] `PARSER_CHANGED`
- [ ] `SOURCE_UNAVAILABLE`
- [ ] `RATE_LIMITED`
- [ ] `TIMEOUT`
- [ ] `UNSUPPORTED_PLATFORM`
- [ ] `INTERNAL_ERROR`

## 3. 错误映射清单

- [ ] 未注册 `platform` -> `UNSUPPORTED_PLATFORM`。
- [ ] `store_id` 和 `store_url` 同时缺失 -> `INVALID_URL`。
- [ ] `store_url` 格式非法 -> `INVALID_URL`。
- [ ] provider 判断需要登录 -> `AUTH_REQUIRED`。
- [ ] provider 判断被风控阻断 -> `RISK_BLOCKED`。
- [ ] provider 判断店铺关闭或不存在 -> `STORE_UNAVAILABLE`。
- [ ] provider 判断店铺为空 -> `NO_PRODUCTS`。
- [ ] provider 解析不到必填商品字段 -> `PARSER_CHANGED` 或 `PARTIAL_OK`。
- [ ] provider 来源不可访问 -> `SOURCE_UNAVAILABLE`。
- [ ] provider 命中限流 -> `RATE_LIMITED`。
- [ ] provider 超时 -> `TIMEOUT`。
- [ ] 未分类异常 -> `INTERNAL_ERROR`。

## 4. 能力声明清单

`GET /capabilities` 至少返回：

- [ ] `module`
- [ ] `version`
- [ ] `providers[].platform`
- [ ] `providers[].source_type`
- [ ] `providers[].requires_auth`
- [ ] `providers[].uses_browser`
- [ ] `providers[].risk_block_possible`
- [ ] `providers[].supported_fields`

每个 provider 的 `source_type` 只能使用：

- `OFFICIAL_AUTHORIZED_API`
- `COMPLIANT_THIRD_PARTY_SOURCE`
- `AUTHORIZED_INTERNAL_COLLECTOR`
- `MANUAL_IMPORT`

## 5. 运维接口清单

### 5.1 `GET /health`

- [ ] 返回 `status`，可取 `OK` 或 `DEGRADED`。
- [ ] 返回 `module`。
- [ ] 返回 `version`。
- [ ] 返回 `provider_count`。
- [ ] 不返回凭据、Cookie、代理地址或真实目标信息。

### 5.2 `POST /snapshot/fetch`

- [ ] 正常响应和错误响应均返回 JSON。
- [ ] 所有响应均回传 `trace_id`。
- [ ] 对业务可判定错误返回对应 `status`。
- [ ] HTTP 层可统一使用 200 表达业务状态，也可对非法 JSON 使用 400；业务判断以 `status` 为准。

## 6. 测试契约清单

- [ ] 请求模型校验测试覆盖缺失 `platform`。
- [ ] 请求模型校验测试覆盖缺失目标标识。
- [ ] provider 路由测试覆盖未支持平台。
- [ ] 状态码映射测试覆盖全部枚举。
- [ ] 商品标准化测试覆盖必填字段。
- [ ] 快照语义测试覆盖 `total_products`、`fetched_count`、`completeness`。
- [ ] `GET /capabilities` 测试覆盖来源边界字段。
- [ ] `GET /health` 测试覆盖不泄露敏感配置。
- [ ] fixture 只使用合成店铺和合成商品。

## 7. 公开仓库边界

- [ ] `config/` 只能放无凭据示例配置。
- [ ] `fixtures/` 只能放合成数据。
- [ ] 测试不得依赖真实店铺、真实账号或真实平台登录态。
- [ ] 文档不得包含真实目标标识、Cookie、token、生产 trace 或请求响应日志。

