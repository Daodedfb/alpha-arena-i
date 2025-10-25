# Linux 服务器部署指南

## 🐧 适用于 Debian/Ubuntu 服务器

---

## 📋 问题诊断

您遇到的错误：
```
'utf-8' codec can't decode byte 0xb6 in position 380: invalid start byte
```

**原因**：Windows系统创建的JSON文件在Linux上读取时出现编码冲突。

**解决方案**：已修复所有文件读写操作，并提供自动修复工具。

---

## 🚀 快速部署（5分钟）

### 方法1：自动部署脚本（推荐）

```bash
# 1. 上传项目到服务器
# 2. 进入项目目录
cd /path/to/AlphaArena-main

# 3. 赋予脚本执行权限
chmod +x deploy_linux.sh

# 4. 运行部署脚本
./deploy_linux.sh
```

脚本会自动：
- ✅ 检查Python环境
- ✅ 创建虚拟环境
- ✅ 安装依赖包
- ✅ 修复编码问题
- ✅ 测试API连接
- ✅ 准备运行环境

### 方法2：手动部署

```bash
# 1. 安装Python 3.8+
sudo apt update
sudo apt install python3 python3-pip python3-venv -y

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install --upgrade pip
pip install -r requirements.txt

# 4. 修复编码问题
python3 fix_encoding_linux.py

# 5. 配置.env文件
nano .env
```

在 `.env` 文件中添加：
```properties
# OKX API 配置
OKX_API_KEY=your_api_key
OKX_API_SECRET=your_api_secret
OKX_PASSPHRASE=your_passphrase
OKX_TESTNET=false

# DeepSeek AI API 配置
DEEPSEEK_API_KEY=sk-your_key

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
```

```bash
# 6. 测试API
python3 check_okx_api.py
python3 check_deepseek_api.py

# 7. 启动机器人
python3 alpha_arena_bot.py
```

---

## 🔧 编码问题修复工具

如果遇到编码错误，运行修复工具：

```bash
python3 fix_encoding_linux.py
```

这个工具会：
1. 🔍 检查所有JSON文件的编码
2. 🔄 自动转换为UTF-8
3. 💾 备份损坏的文件
4. ✨ 重新创建干净的文件

---

## 🎮 运行模式

### 前台运行（测试用）
```bash
source venv/bin/activate
python3 alpha_arena_bot.py
```

**优点**：可以直接看到日志输出  
**缺点**：关闭终端会停止运行

### 后台运行（生产环境）

#### 使用 nohup
```bash
nohup python3 alpha_arena_bot.py > bot.log 2>&1 &
```

#### 使用 screen
```bash
# 安装screen
sudo apt install screen -y

# 创建新会话
screen -S alpha_arena

# 在screen中启动机器人
source venv/bin/activate
python3 alpha_arena_bot.py

# 按 Ctrl+A 然后按 D 退出screen（机器人继续运行）

# 重新连接
screen -r alpha_arena
```

#### 使用 systemd（推荐生产环境）

创建服务文件：
```bash
sudo nano /etc/systemd/system/alpha-arena.service
```

添加内容：
```ini
[Unit]
Description=Alpha Arena Trading Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/AlphaArena-main
Environment="PATH=/path/to/AlphaArena-main/venv/bin"
ExecStart=/path/to/AlphaArena-main/venv/bin/python3 alpha_arena_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
# 重新加载systemd
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start alpha-arena

# 开机自启
sudo systemctl enable alpha-arena

# 查看状态
sudo systemctl status alpha-arena

# 查看日志
sudo journalctl -u alpha-arena -f
```

---

## 📊 监控和管理

### 查看日志
```bash
# 实时查看最新日志
tail -f logs/alpha_arena_$(date +%Y%m%d).log

# 查看最近100行
tail -n 100 logs/alpha_arena_*.log

# 查看AI决策
cat ai_decisions.json | jq '.'
```

### 停止机器人
```bash
# nohup方式
pkill -f alpha_arena_bot.py

# systemd方式
sudo systemctl stop alpha-arena

# screen方式
screen -r alpha_arena
# 然后按 Ctrl+C
```

### Web仪表板
```bash
# 启动仪表板
python3 web_dashboard.py

# 后台运行
nohup python3 web_dashboard.py > dashboard.log 2>&1 &

# 访问（需要配置防火墙）
# http://your_server_ip:5000
```

---

## 🔒 安全配置

### 防火墙设置
```bash
# 如果需要远程访问Web仪表板
sudo ufw allow 5000/tcp

# 查看防火墙状态
sudo ufw status
```

### 文件权限
```bash
# 保护.env文件
chmod 600 .env

# 设置日志目录权限
chmod 755 logs
```

---

## 🐛 常见问题

### Q1: 编码错误

**错误**：`'utf-8' codec can't decode byte 0xb6`

**解决**：
```bash
python3 fix_encoding_linux.py
```

### Q2: 模块未找到

**错误**：`ModuleNotFoundError: No module named 'xxx'`

**解决**：
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Q3: 权限被拒绝

**错误**：`Permission denied`

**解决**：
```bash
chmod +x deploy_linux.sh
chmod +x *.sh
```

### Q4: API连接失败

**错误**：`401 Unauthorized`

**解决**：
```bash
# 检查API配置
cat .env | grep API

# 重新测试
python3 check_okx_api.py
python3 check_deepseek_api.py
```

### Q5: 端口被占用

**错误**：`Address already in use`

**解决**：
```bash
# 查找占用端口的进程
sudo lsof -i :5000

# 杀死进程
sudo kill -9 <PID>
```

---

## 📈 性能优化

### 系统资源

最低配置：
- **CPU**: 1核
- **内存**: 512MB
- **磁盘**: 1GB

推荐配置：
- **CPU**: 2核
- **内存**: 2GB
- **磁盘**: 10GB

### 定期维护

```bash
# 每周清理旧日志
find logs/ -name "*.log" -mtime +7 -delete

# 备份重要数据
tar -czf backup_$(date +%Y%m%d).tar.gz \
  .env ai_decisions.json performance_data.json runtime_state.json

# 更新依赖
pip install --upgrade -r requirements.txt
```

---

## 🔄 更新部署

当代码更新后：

```bash
# 1. 停止机器人
sudo systemctl stop alpha-arena
# 或
pkill -f alpha_arena_bot.py

# 2. 备份数据
cp ai_decisions.json ai_decisions.json.backup
cp performance_data.json performance_data.json.backup

# 3. 拉取新代码
git pull
# 或手动上传新文件

# 4. 更新依赖
source venv/bin/activate
pip install --upgrade -r requirements.txt

# 5. 修复编码（如有必要）
python3 fix_encoding_linux.py

# 6. 重新启动
sudo systemctl start alpha-arena
# 或
python3 alpha_arena_bot.py
```

---

## 📞 技术支持

如遇到问题：

1. 查看日志：`tail -f logs/alpha_arena_*.log`
2. 运行诊断：`python3 fix_encoding_linux.py`
3. 测试API：`python3 check_okx_api.py`
4. 检查配置：`cat .env`

---

## ✅ 部署检查清单

- [ ] Python 3.8+ 已安装
- [ ] 虚拟环境已创建
- [ ] 依赖包已安装
- [ ] .env 文件已配置
- [ ] OKX API 测试通过
- [ ] DeepSeek API 测试通过
- [ ] 编码问题已修复
- [ ] 日志目录存在
- [ ] 防火墙已配置（如需Web访问）
- [ ] 后台运行方式已选择
- [ ] 监控脚本已设置

全部完成后，您的机器人就可以在Linux服务器上24/7稳定运行了！🚀

---

## 🎯 快速启动命令

```bash
# 一键部署
./deploy_linux.sh

# 一键启动
source venv/bin/activate && python3 alpha_arena_bot.py

# 一键后台运行
nohup python3 alpha_arena_bot.py > bot.log 2>&1 &

# 一键查看日志
tail -f logs/alpha_arena_*.log
```

祝部署顺利！💪

