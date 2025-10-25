# 🚀 OKX交易机器人配置指南

## 📋 快速配置步骤

### 步骤 1：获取OKX API密钥

1. 登录 [OKX官网](https://www.okx.com)
2. 点击右上角头像 → **API**
3. 点击 **创建API** 

#### ⚠️ 创建API时的重要设置：

**API名称**：随意填写，如 "AlphaArena Bot"

**Passphrase**：**自己设置一个密码短语**（例如：`MyBot2025`）
- ⚠️ 这个密码非常重要，丢失无法找回
- ⚠️ 不是您的登录密码
- ⚠️ 创建后只显示一次，请立即复制保存

**API权限**：
- ✅ **读取** - 必选
- ✅ **交易** - 必选
- ❌ **提现** - 不要选（更安全）

**IP白名单**（可选但推荐）：
- 如果在固定IP服务器运行，建议添加IP白名单
- 本地测试可以留空或填写 `0.0.0.0/0`（允许所有IP）

#### 📝 创建完成后，您会获得：
- **API Key** - 一串字符串
- **Secret Key** - 一串字符串
- **Passphrase** - 您刚才自己设置的密码短语

⚠️ **这三个信息只显示一次，请立即保存到安全的地方！**

---

### 步骤 2：配置 `.env` 文件

在项目根目录创建 `.env` 文件：

```bash
# ==================== OKX API配置 ====================
# ⚠️ 三个参数缺一不可！

OKX_API_KEY=你的API_Key
OKX_API_SECRET=你的Secret_Key
OKX_PASSPHRASE=你刚才设置的密码短语

# 是否使用模拟交易
# false = 真实交易（实盘）
# true = 模拟交易（测试盘）
OKX_TESTNET=false

# ==================== DeepSeek API配置 ====================
# 获取地址：https://platform.deepseek.com/api_keys

DEEPSEEK_API_KEY=你的DeepSeek_API_Key

# ==================== 交易配置 ====================

# 初始资金（USDT）
INITIAL_CAPITAL=20

# 单次最大仓位百分比（建议5-15%）
MAX_POSITION_PCT=10

# 默认杠杆倍数（建议3-5倍）
DEFAULT_LEVERAGE=3

# 交易间隔（秒，建议120-300）
TRADING_INTERVAL_SECONDS=120

# 交易对列表（OKX永续合约格式，用逗号分隔）
# 格式：币种-USDT-SWAP
TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
```

---

### 步骤 3：测试API连接

#### 先用模拟盘测试（强烈建议）

在 `.env` 中设置：
```bash
OKX_TESTNET=true
```

然后运行：
```bash
start_okx.bat
```

如果看到以下信息，说明配置成功：
```
[OK] 实际余额: $10000.00
[OK] 增强功能已启用
```

#### 切换到实盘（确认测试无误后）

在 `.env` 中修改：
```bash
OKX_TESTNET=false
```

---

## ⚠️ 常见错误排查

### 错误1：`APIKey does not match current environment` (50101)

**原因**：API Key的环境与配置不匹配

**解决方案**：
- 检查您创建的API是**实盘API**还是**模拟盘API**
- 如果是实盘API，设置 `OKX_TESTNET=false`
- 如果是模拟盘API，设置 `OKX_TESTNET=true`

**如何区分**：
- 登录OKX → API管理
- 查看API所在的标签页：
  - "实盘API" → `OKX_TESTNET=false`
  - "模拟盘API" → `OKX_TESTNET=true`

---

### 错误2：`Invalid Sign` (50113)

**原因**：API签名错误

**解决方案**：
1. 检查 `OKX_API_KEY`、`OKX_API_SECRET`、`OKX_PASSPHRASE` 是否完全正确
2. 确认Passphrase没有多余的空格
3. 确认复制时没有遗漏任何字符

---

### 错误3：`Permission Denied` (50104)

**原因**：API权限不足

**解决方案**：
1. 登录OKX → API管理
2. 编辑您的API
3. 确保勾选了 **读取** 和 **交易** 权限

---

### 错误4：`IP Restricted` (50112)

**原因**：IP地址不在白名单中

**解决方案**：
1. 登录OKX → API管理
2. 编辑您的API
3. 选择以下之一：
   - **不限制IP**（测试阶段可用）
   - **添加当前IP**到白名单

---

## 🔒 安全建议

### 1. API密钥安全
- ✅ 不要将API密钥提交到Git仓库
- ✅ 不要分享给任何人
- ✅ 定期更换API密钥
- ✅ 使用IP白名单限制访问

### 2. 权限设置
- ✅ 只给 **读取** + **交易** 权限
- ❌ 不要给 **提现** 权限
- ✅ 使用子账户进行交易（更安全）

### 3. 资金管理
- ✅ 先在模拟盘测试
- ✅ 初始只投入小额资金测试
- ✅ 设置合理的止损比例
- ✅ 定期检查交易记录

---

## 📞 获取帮助

### OKX API密钥问题
- OKX API文档：https://www.okx.com/docs-v5/
- OKX在线客服：https://www.okx.com/support

### DeepSeek API密钥
- DeepSeek平台：https://platform.deepseek.com
- API文档：https://platform.deepseek.com/docs

---

## ✅ 配置完成检查清单

在开始真实交易前，请确认：

- [ ] 已获取OKX API Key、Secret Key、Passphrase
- [ ] 已获取DeepSeek API Key
- [ ] 已创建 `.env` 文件并填写所有参数
- [ ] 已在模拟盘成功测试
- [ ] 已设置合理的交易参数（杠杆、仓位比例）
- [ ] 已理解交易风险
- [ ] 已设置API权限（只读取+交易，不提现）
- [ ] （可选）已设置IP白名单

全部确认后，运行 `start_okx.bat` 开始交易！🚀

---

## 🎯 下一步

配置完成后，您可以：

1. **启动交易机器人**：
   ```bash
   start_okx.bat
   ```

2. **查看实时监控面板**：
   ```bash
   python web_dashboard.py
   ```
   然后访问：http://localhost:5000

3. **查看交易日志**：
   ```bash
   logs/alpha_arena_YYYYMMDD.log
   ```

祝您交易顺利！💰

