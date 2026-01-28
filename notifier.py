"""
消息推送模块
支持 Telegram Bot API 发送通知
"""
import requests
import logging
from typing import List, Dict
import config

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Telegram 消息推送器"""

    def __init__(self):
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.api_base_url = f'https://api.telegram.org/bot{self.bot_token}'

    def send_message(self, text: str, parse_mode: str = 'Markdown') -> bool:
        """
        发送消息到 Telegram

        Args:
            text: 消息文本
            parse_mode: 解析模式（Markdown 或 HTML）

        Returns:
            发送成功返回 True，失败返回 False
        """
        url = f'{self.api_base_url}/sendMessage'
        payload = {
            'chat_id': self.chat_id,
            'text': text,
            'parse_mode': parse_mode,
            'disable_web_page_preview': False
        }

        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.debug('Telegram 消息发送成功')
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f'Telegram 消息发送失败: {e}')
            return False

    def format_topic_message(self, topic: Dict, category_name: str = '') -> str:
        """
        格式化帖子消息为 Markdown

        Args:
            topic: 帖子数据字典
            category_name: 分类名称

        Returns:
            格式化的消息文本
        """
        # 提取关键信息
        title = topic.get('title', '无标题')
        topic_id = topic.get('id', 0)
        slug = topic.get('slug', '')
        created_at = topic.get('created_at', '')
        views = topic.get('views', 0)
        posts_count = topic.get('posts_count', 0)
        like_count = topic.get('like_count', 0)

        # 构造 URL
        if slug:
            url = f'{config.LINUXDO_BASE_URL}/t/{slug}/{topic_id}'
        else:
            url = f'{config.LINUXDO_BASE_URL}/t/{topic_id}'

        # 格式化时间（可选）
        time_str = created_at.split('T')[0] if created_at else '未知时间'

        # 构建消息
        message = f"📰 *{self._escape_markdown(title)}*\n\n"

        if category_name:
            message += f"📂 分类: {self._escape_markdown(category_name)}\n"

        message += f"🕒 发布: {time_str}\n"
        message += f"👁 浏览: {views} | 💬 回复: {posts_count} | ❤️ 点赞: {like_count}\n\n"
        message += f"🔗 [查看详情]({url})"

        return message

    def send_topics(self, topics: List[Dict], category_name: str = '') -> int:
        """
        批量发送帖子通知

        Args:
            topics: 帖子列表
            category_name: 分类名称

        Returns:
            成功发送的数量
        """
        if not topics:
            logger.info('没有需要发送的帖子')
            return 0

        success_count = 0

        for topic in topics:
            message = self.format_topic_message(topic, category_name)
            if self.send_message(message):
                success_count += 1
            else:
                logger.warning(f'帖子 {topic.get("id")} 发送失败')

        logger.info(f'成功发送 {success_count}/{len(topics)} 条消息')
        return success_count

    def send_summary(self, topics: List[Dict], category_name: str = '') -> bool:
        """
        发送新闻摘要（多条合并为一条消息）

        Args:
            topics: 帖子列表
            category_name: 分类名称

        Returns:
            发送成功返回 True
        """
        if not topics:
            return False

        # 构建摘要消息
        header = f"📬 *Linux\\.do {self._escape_markdown(category_name)} 更新*\n"
        header += f"共 {len(topics)} 条新帖子\n\n"

        items = []
        for i, topic in enumerate(topics, 1):
            title = self._escape_markdown(topic.get('title', '无标题'))
            topic_id = topic.get('id', 0)
            slug = topic.get('slug', '')

            if slug:
                url = f'{config.LINUXDO_BASE_URL}/t/{slug}/{topic_id}'
            else:
                url = f'{config.LINUXDO_BASE_URL}/t/{topic_id}'

            items.append(f"{i}\\. [{title}]({url})")

        message = header + '\n'.join(items)

        return self.send_message(message)

    def send_test_message(self) -> bool:
        """
        发送测试消息

        Returns:
            发送成功返回 True
        """
        message = (
            "🤖 *Linux\\.do 新闻推送机器人测试*\n\n"
            "✅ 配置正确，机器人运行正常！\n\n"
            "接下来将每 30 分钟检查一次新帖子并推送。"
        )
        return self.send_message(message)

    @staticmethod
    def _escape_markdown(text: str) -> str:
        """
        转义 Markdown 特殊字符

        Args:
            text: 原始文本

        Returns:
            转义后的文本
        """
        # Telegram MarkdownV2 需要转义的字符
        special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
        for char in special_chars:
            text = text.replace(char, f'\\{char}')
        return text
