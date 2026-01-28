"""
配置管理模块
从 .env 文件加载配置
"""
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# Telegram 配置
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

# Linux.do 配置
LINUXDO_BASE_URL = 'https://linux.do'
LINUXDO_CATEGORY = os.getenv('LINUXDO_CATEGORY', '前沿快讯')

# 请求配置
REQUEST_INTERVAL = int(os.getenv('REQUEST_INTERVAL', '3'))
MAX_TOPICS_PER_RUN = int(os.getenv('MAX_TOPICS_PER_RUN', '10'))

# 日志配置
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# 测试配置
SEND_TEST_MESSAGE = os.getenv('SEND_TEST_MESSAGE', 'false').lower() == 'true'

# 数据文件路径
DATA_DIR = 'data'
SENT_TOPICS_FILE = os.path.join(DATA_DIR, 'sent_topics.json')

# User-Agent（标识自己）
USER_AGENT = 'LinuxDoNewsBot/1.0 (Python/requests)'

def validate_config():
    """验证必要的配置是否存在"""
    errors = []

    if not TELEGRAM_BOT_TOKEN:
        errors.append('❌ TELEGRAM_BOT_TOKEN 未设置')

    if not TELEGRAM_CHAT_ID:
        errors.append('❌ TELEGRAM_CHAT_ID 未设置')

    if errors:
        print('\n配置错误：')
        for error in errors:
            print(f'  {error}')
        print('\n请在 .env 文件中配置以上参数')
        print('参考 .env.example 文件了解配置方法\n')
        return False

    return True
