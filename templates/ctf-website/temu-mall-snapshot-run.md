# Temu 竞店快照采集模板

适用场景：给定 Temu 店铺 `mall.html` URL，采集可见商品卡，输出「最新上架候选」与「销量异常」分析。

## 前置条件

- Python 3.11+
- `playwright` 已安装且 Chromium 可用
- 无需 Temu 账户；建议使用 **非 headless** 模式

## 一键流水线

```powershell
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>"
```

可选参数：

| 参数 | 说明 |
|------|------|
| `--latest-limit 20` | 最新上架候选条数 |
| `--headless` | 无头模式（容易被重定向到登录页，不推荐） |
| `--scroll-rounds 12` | 页面滚动轮数 |
| `--wait-ms 2000` | 每轮滚动等待毫秒 |
| `--input <file>` | 复用已有 browser/CDP 导出 |
| `--skip-collect` | 跳过采集，仅分析 `--input` |

## 输出路径（自动按 mall_id 命名）

```text
exports/ctf-website/temu-mall-<MALL_ID>/raw_products.json
reports/misc/temu-mall-<MALL_ID>/analysis.json
reports/misc/temu-mall-<MALL_ID>/report.md
reports/misc/temu-mall-<MALL_ID>/run-manifest.json
```

## 链路说明

```text
store_url(mall_id)
  -> Playwright 打开 mall 页 + 关闭弹窗 + 滚动
  -> DOM 提取 page-card (goods_id/title/price/sold/href)
  -> temu_page_card_lib.normalize
  -> temu_competitor_analysis.analyze_products
  -> report.md + run-manifest.json
```

## 切换其他店铺

只要 URL 含 `mall_id` 即可复用，例如：

```powershell
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=1234567890123"
```

脚本会自动规范化为：

`https://www.temu.com/mall.html?mall_id=1234567890123`

## 一键流水线（推荐加 --interactive）

```powershell
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>" `
  --interactive
```

首次运行会打开浏览器并复用 `exports/ctf-website/.playwright-temu-profile`。
看到商品列表后回到终端按 Enter，后续同机重复跑成功率更高。

## 登录墙 / 无数据时

若输出 `AUTH_REQUIRED` 或 `NO_PRODUCTS`，通常是 Playwright 被重定向到 `login.html`。

可选方案：

1. **复用浏览器导出（推荐，无需账户）**

```powershell
# 先在普通浏览器打开店铺页，再用 Cursor/CDP 导出 JSON，然后：
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>" `
  --input "path/to/cdp-export.json"
```

2. **复用本机浏览器 Cookie**

```powershell
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>" `
  --user-data-dir "C:\path\to\playwright-temu-profile"
```

3. **调试当前页面状态**

```powershell
python scripts/ctf-website/temu_mall_collect_debug.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>"
```

| 情况 | 结果 |
|------|------|
| headless 被重定向登录 | `NO_PRODUCTS` 或 `RISK_BLOCKED` |
| 登录/验证码弹窗未关闭 | 商品数偏少或无法切换「新着」tab |
| 仅首屏/部分 SKU 可见 | `completeness: PARTIAL` |
| 不同 locale（jp/us） | 可采集，但价格/销量文案解析以 JP/EN 为主 |
| 无 `mall_id` 的 URL | 直接报错，不执行 |

## 复用 browser/CDP 导出

若 Cursor 浏览器已打开目标店铺，可先把 CDP 导出保存为 JSON，再：

```powershell
python scripts/ctf-website/temu_mall_snapshot_pipeline.py `
  --store-url "https://www.temu.com/mall.html?mall_id=<MALL_ID>" `
  --input "path/to/cdp-export.json"
```

## 定时差分（推荐）

保留每次 `raw_products.json` 快照，对比：

- 新出现 `goods_id` => 真正新品
- `sold_num` 增量 / 时间 => 销量增速异常

## 相关文件

- 共享库：`scripts/ctf-website/temu_page_card_lib.py`
- 采集器：`scripts/ctf-website/temu_mall_page_card_collect.py`
- 分析器：`scripts/ctf-website/temu_competitor_analysis.py`
- 外部模块：`tools/competitor-snapshot/`
