# DeepSeek API 配置修复指南

## 问题诊断

您的API密钥格式正确（sk-开头），但认证失败。可能的原因：

### 1️⃣ API密钥无效或已过期

**解决方案：重新生成API密钥**

1. 访问 DeepSeek 平台：https://platform.deepseek.com/
2. 登录您的账户
3. 进入「API Keys」页面
4. **删除旧密钥**，点击「Create API Key」创建新密钥
5. 复制新生成的API密钥（sk-开头，完整复制）

### 2️⃣ 账户余额不足

DeepSeek 提供 **$5 免费额度**，用完后需要充值。

**检查余额：**
- 访问：https://platform.deepseek.com/usage
- 查看「剩余额度」

**充值方法：**
- 访问：https://platform.deepseek.com/top_up
- 最低充值 $5

### 3️⃣ API密钥复制不完整

**症状：** 密钥以 `sk-` 开头但长度不够

**解决方案：**
- 确保完整复制整个密钥（通常70+字符）
- 不要包含空格或换行符
- 正确格式：`sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

---

## 📝 更新配置

### 方法1：手动编辑 .env 文件

如果项目根目录没有 `.env` 文件，创建一个：

```bash
# 在项目根目录创建 .env 文件
notepad .env
```

添加以下内容（替换为您的实际密钥）：

```properties
# OKX API 配置
OKX_API_KEY=your_okx_api_key_here
OKX_API_SECRET=your_okx_api_secret_here
OKX_PASSPHRASE=your_okx_passphrase_here
OKX_TESTNET=false

# DeepSeek AI API 配置（重要！）
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 交易配置
TRADING_SYMBOLS=BTC-USDT-SWAP,ETH-USDT-SWAP,SOL-USDT-SWAP
INITIAL_USDT_BALANCE=10000
MAX_POSITION_PCT=10
DEFAULT_LEVERAGE=3
MAX_LEVERAGE=5
STOP_LOSS_PCT=2.5
TAKE_PROFIT_PCT=5.0
MAX_DRAWDOWN_PCT=15
TRADING_INTERVAL_SECONDS=300

# Web Dashboard 配置
FLASK_PORT=5000
```

### 方法2：使用 PowerShell 更新

```powershell
# 在项目目录运行
$env:DEEPSEEK_API_KEY="sk-你的新密钥"

# 或直接写入.env文件
Add-Content -Path .env -Value "DEEPSEEK_API_KEY=sk-你的新密钥"
```

---

## ✅ 验证配置

更新密钥后，运行验证脚本：

```powershell
cd C:\Users\Administrator\Downloads\AlphaArena-main
.\venv\Scripts\activate
python check_deepseek_api.py
```

如果看到「✅ API连接成功！」，说明配置正确。

---

## 🚨 常见错误

### 错误1：401 Unauthorized
**原因：** API密钥无效
**解决：** 重新生成密钥

### 错误2：429 Too Many Requests
**原因：** 调用频率超限
**解决：** 等待1分钟后再试

### 错误3：402 Payment Required
**原因：** 账户余额不足
**解决：** 充值账户

---

## 📞 需要帮助？

- DeepSeek 文档：https://platform.deepseek.com/docs
- API Keys 管理：https://platform.deepseek.com/api_keys
- 账户充值：https://platform.deepseek.com/top_up
- 使用统计：https://platform.deepseek.com/usage

---

## 🔐 安全提示

1. ⚠️ **不要分享您的API密钥**
2. ⚠️ **不要提交.env文件到Git**
3. ⚠️ **定期轮换API密钥**
4. ⚠️ **监控API使用量和费用**

---

完成配置后，再次运行机器人：

```powershell
start_okx.bat
```

