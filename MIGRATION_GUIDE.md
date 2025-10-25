# 🔄 币安 → OKX 迁移指南

本项目已从币安（Binance）交易所迁移至OKX交易所。本文档说明主要变化和配置步骤。

## 📋 主要变化

### 1. **API配置变化**

**之前（Binance）：**
```bash
BINANCE_API_KEY=xxx
BINANCE_API_SECRET=xxx
BINANCE_TESTNET=false
```

**现在（OKX）：**
```bash
OKX_API_KEY=xxx
OKX_API_SECRET=xxx
OKX_PASSPHRASE=xxx  # ⚠️ 新增：OKX 需要 Passphrase
OKX_TESTNET=false
```

### 2. **交易对格式变化**

**之前（Binance）：**
```bash
TRADING_SYMBOLS=BTCUSDT,ETHUSDT,SOLUSDT
```

**现在（OKX）：**
```bash
TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
```

### 3. **代码文件变化**

| 之前 | 现在 | 说明 |
|-----|------|------|
| `binance_client.py` | `okx_client.py` | API客户端 |
| 所有引用 `BinanceClient` | 改为 `OKXClient` | 类名更改 |

---

## 🚀 迁移步骤

### 步骤 1：获取 OKX API 密钥

1. 登录 [OKX](https://www.okx.com)
2. 进入 **API** → **创建API密钥**
3. 记录三个参数：
   - **API Key**
   - **Secret Key**
   - **Passphrase**（自己设置的密码短语）

⚠️ **重要**：OKX 的 Passphrase 是您在创建API时自己设置的密码，不是登录密码！

### 步骤 2：配置权限

在OKX API设置中，确保启用：
- ✅ **读取** - 查看账户信息
- ✅ **交易** - 下单、平仓
- ❌ **提现** - 不需要（更安全）

### 步骤 3：更新 `.env` 文件

复制 `.env.example` 为 `.env`：
```bash
cp .env.example .env
```

编辑 `.env` 并填入您的API密钥：
```bash
OKX_API_KEY=your_api_key
OKX_API_SECRET=your_secret_key
OKX_PASSPHRASE=your_passphrase

DEEPSEEK_API_KEY=your_deepseek_key

TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
```

### 步骤 4：测试连接

先使用模拟交易测试：
```bash
# 在 .env 中设置
OKX_TESTNET=true
```

运行测试：
```bash
python3 alpha_arena_bot.py
```

如果看到 `[OK] 实际余额: $xxx` 则表示连接成功。

### 步骤 5：正式运行

确认测试无误后，切换到实盘：
```bash
# 在 .env 中设置
OKX_TESTNET=false
```

启动机器人：
```bash
./start.sh
```

---

## 🔍 API 差异对比

| 功能 | Binance | OKX | 差异 |
|-----|---------|-----|------|
| **API认证** | Key + Secret | Key + Secret + Passphrase | OKX 多一个 Passphrase |
| **交易对格式** | `BTCUSDT` | `BTC-USDT-SWAP` | OKX 使用连字符 |
| **持仓模式** | 单向/双向 | 单向/双向 | 相同 |
| **杠杆范围** | 1-125x | 1-125x | 相同 |
| **最小订单** | $20 名义价值 | $20 名义价值 | 相同 |
| **手续费** | Taker 0.04% | Taker 0.05% | OKX 稍高 |

---

## ⚠️ 注意事项

### 1. **Passphrase 丢失**
- OKX 的 Passphrase 如果丢失无法找回
- 只能删除旧API，重新创建新的

### 2. **IP 白名单（强烈建议）**
- 在 OKX API 设置中添加您的服务器IP
- 可以防止API密钥泄露后被盗用

### 3. **资金安全**
- 建议只给API **读取+交易**权限
- 不要开启**提现**权限
- 定期检查API使用记录

### 4. **测试环境**
- OKX 模拟交易环境与真实环境使用同一域名
- 通过 API Header 的 `x-simulated-trading: 1` 区分

---

## 🆘 常见问题

### Q1: 提示 "API签名错误"
**A**: 检查三个参数是否全部正确填写，特别是 Passphrase

### Q2: 提示 "交易对不存在"
**A**: 确认交易对格式为 `BTC-USDT-SWAP`（永续合约），不是 `BTCUSDT`

### Q3: 如何查看 OKX API 调用记录？
**A**: OKX 网页 → API → 查看日志

### Q4: 可以同时使用币安和OKX吗？
**A**: 当前版本不支持，需要选择一个交易所

### Q5: 之前的交易数据会丢失吗？
**A**: 不会。`performance_data.json` 保留了所有历史数据

---

## 📞 技术支持

如果遇到问题：
1. 检查 `logs/` 目录下的日志文件
2. 确认 API 密钥权限正确
3. 验证交易对格式是否正确
4. 参考 OKX API 文档：https://www.okx.com/docs-v5/

---

## ✅ 迁移检查清单

迁移前请确认：

- [ ] 已获取 OKX API Key、Secret、Passphrase
- [ ] API 权限已设置（读取+交易）
- [ ] `.env` 文件已更新为 OKX 配置
- [ ] 交易对格式已更改为 `币种-USDT-SWAP`
- [ ] 已在模拟环境测试成功
- [ ] 已设置 IP 白名单（可选但推荐）
- [ ] 已备份原有的 `performance_data.json`

全部确认后即可开始使用！🚀

