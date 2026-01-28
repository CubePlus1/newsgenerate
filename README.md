# Linux.do 新闻推送机器人 🤖

自动获取 Linux.do 论坛"前沿快讯"板块的最新帖子，并推送到 Telegram。

## ✨ 特性

- ✅ 基于官方 Discourse API，安全合规
- ✅ 智能去重，不会重复推送
- ✅ 频率控制，避免触发限制
- ✅ Telegram Bot 推送，支持富文本
- ✅ 完整日志记录
- ✅ 定时任务支持（cron/GitHub Actions）

## 📋 功能

- 每 30 分钟自动检查新帖子
- 推送帖子标题、发布时间、浏览数、回复数等信息
- 支持自定义板块（不仅限于"前沿快讯"）
- 自动清理旧记录，保持数据文件精简

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Telegram Bot

#### 创建 Bot
1. 在 Telegram 搜索 `@BotFather`
2. 发送 `/newbot` 创建新机器人
3. 按提示设置机器人名称和用户名
4. 获取 **Bot Token**（格式：`123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`）

#### 获取 Chat ID
1. 在 Telegram 搜索你的机器人并发送 `/start`
2. 访问以下 URL（替换 `<YOUR_BOT_TOKEN>`）：
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
3. 在返回的 JSON 中找到 `"chat":{"id":123456789}`，这就是你的 **Chat ID**

### 3. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入真实配置：

```env
# Telegram Bot 配置
TELEGRAM_BOT_TOKEN=你的_bot_token
TELEGRAM_CHAT_ID=你的_chat_id

# Linux.do 配置
LINUXDO_CATEGORY=前沿快讯
REQUEST_INTERVAL=3
MAX_TOPICS_PER_RUN=10

# 日志配置
LOG_LEVEL=INFO

# 首次运行建议开启测试消息
SEND_TEST_MESSAGE=true
```

### 4. 运行测试

首次运行，测试配置是否正确：

```bash
python main.py
```

如果配置正确，你会在 Telegram 收到测试消息和最新的帖子推送。

## ⏰ 设置定时任务

### 方案 A：使用 cron（Linux/macOS）

编辑 crontab：

```bash
crontab -e
```

添加以下行（每 30 分钟执行一次）：

```cron
*/30 * * * * cd /path/to/newsgenerate && /usr/bin/python3 main.py >> cron.log 2>&1
```

### 方案 B：使用 Windows 任务计划程序

1. 打开"任务计划程序"
2. 创建基本任务
3. 触发器：每 30 分钟
4. 操作：启动程序
   - 程序：`python.exe`
   - 参数：`main.py`
   - 起始于：项目目录路径

### 方案 C：使用 GitHub Actions

创建 `.github/workflows/linuxdo-news.yml`：

```yaml
name: Linux.do News Push

on:
  schedule:
    # 每 6 小时执行一次（GitHub Actions 限制）
    - cron: '0 */6 * * *'
  workflow_dispatch:  # 支持手动触发

jobs:
  push-news:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run bot
        env:
          TELEGRAM_BOT_TOKEN: ${{ secrets.TELEGRAM_BOT_TOKEN }}
          TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}
        run: python main.py

      - name: Commit updated data
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "GitHub Action"
          git add data/sent_topics.json
          git diff --quiet && git diff --staged --quiet || git commit -m "Update sent topics"
          git push
```

在 GitHub 仓库的 Settings > Secrets 中添加：
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

## 📂 项目结构

```
newsgenerate/
├── config.py              # 配置管理（读取 .env）
├── linuxdo_api.py         # Linux.do API 封装
├── notifier.py            # Telegram 消息推送
├── storage.py             # 数据存储（去重）
├── main.py                # 主程序入口
├── requirements.txt       # Python 依赖
├── .env                   # 环境变量配置（需自行创建）
├── .env.example           # 配置示例
├── README.md              # 说明文档
├── data/
│   └── sent_topics.json   # 已推送帖子记录
└── linuxdo_bot.log        # 运行日志
```

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 | 必填 |
|--------|------|--------|------|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token | - | ✅ |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID | - | ✅ |
| `LINUXDO_CATEGORY` | 监控的板块名称 | `前沿快讯` | ❌ |
| `REQUEST_INTERVAL` | 请求间隔（秒） | `3` | ❌ |
| `MAX_TOPICS_PER_RUN` | 每次最多获取帖子数 | `10` | ❌ |
| `LOG_LEVEL` | 日志级别 | `INFO` | ❌ |
| `SEND_TEST_MESSAGE` | 是否发送测试消息 | `false` | ❌ |

### 修改监控板块

如果你想监控其他板块（如"开发调优"、"技术分享"等），只需修改 `.env` 中的 `LINUXDO_CATEGORY`：

```env
LINUXDO_CATEGORY=开发调优
```

## 📊 日志

程序运行日志会同时输出到：
- 控制台（stdout）
- `linuxdo_bot.log` 文件

日志级别可通过 `LOG_LEVEL` 配置：
- `DEBUG`：详细调试信息
- `INFO`：常规运行信息（推荐）
- `WARNING`：警告信息
- `ERROR`：错误信息

## ⚠️ 注意事项

### 频率限制

Linux.do 基于 Discourse 平台，有以下频率限制：
- 全局：200 请求/分钟，50 请求/10秒
- 本项目设置：3 秒/请求（约 20 请求/分钟）

**建议**：
- 不要修改 `REQUEST_INTERVAL` 为小于 3 秒
- 如果触发 429 状态码，程序会自动等待重试

### 封号风险

- ✅ **低风险**：使用官方 API 访问公开数据（本项目方案）
- ⚠️ **中风险**：高频请求（已通过频率控制避免）
- ❌ **高风险**：使用账号 API Key 进行自动化操作（本项目不涉及）

### 数据存储

- 已推送帖子记录存储在 `data/sent_topics.json`
- 自动保留最新 1000 条记录
- 如需重置，删除此文件即可

## 🐛 故障排除

### 问题 1：Telegram 消息发送失败

**解决方案**：
1. 检查 `TELEGRAM_BOT_TOKEN` 和 `TELEGRAM_CHAT_ID` 是否正确
2. 确保你已向 Bot 发送过 `/start`
3. 检查网络连接（可能需要代理访问 Telegram API）

### 问题 2：获取不到帖子

**解决方案**：
1. 检查板块名称是否正确（区分大小写）
2. 运行后查看日志中的可用分类列表
3. 确认网络可以访问 https://linux.do

### 问题 3：频率限制错误（HTTP 429）

**解决方案**：
- 程序会自动等待重试，无需手动处理
- 如果频繁出现，增加 `REQUEST_INTERVAL` 值

## 📝 更新日志

### v1.0.0 (2026-01-28)

- ✅ 初始版本发布
- ✅ 支持 Linux.do API 获取帖子
- ✅ Telegram Bot 推送
- ✅ 智能去重
- ✅ 频率控制
- ✅ 定时任务支持

## 📄 许可证

MIT License

## 🙏 致谢

- [Linux.do](https://linux.do) - 开源技术社区
- [Discourse](https://www.discourse.org/) - 强大的论坛平台
- [Telegram Bot API](https://core.telegram.org/bots/api) - 免费的消息推送服务

## 📧 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。

---

**免责声明**：本工具仅用于个人学习和研究，请遵守 Linux.do 的服务条款，合理使用。
