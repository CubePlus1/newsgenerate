"""
数据存储模块
使用 JSON 存储已推送的帖子 ID，实现去重功能
"""
import json
import os
from datetime import datetime
from typing import Dict, Set
import logging
import config

logger = logging.getLogger(__name__)


class Storage:
    """数据存储管理器"""

    def __init__(self, file_path: str = None):
        self.file_path = file_path or config.SENT_TOPICS_FILE
        self.sent_topics: Dict[str, str] = {}
        self._ensure_data_dir()
        self.load()

    def _ensure_data_dir(self):
        """确保数据目录存在"""
        data_dir = os.path.dirname(self.file_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
            logger.info(f'创建数据目录: {data_dir}')

    def load(self):
        """从文件加载已推送的帖子记录"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.sent_topics = json.load(f)
                logger.info(f'加载了 {len(self.sent_topics)} 条已推送记录')
            except Exception as e:
                logger.error(f'加载数据文件失败: {e}')
                self.sent_topics = {}
        else:
            logger.info('数据文件不存在，将创建新文件')
            self.sent_topics = {}

    def save(self):
        """保存已推送的帖子记录到文件"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.sent_topics, f, ensure_ascii=False, indent=2)
            logger.debug(f'已保存 {len(self.sent_topics)} 条记录到文件')
        except Exception as e:
            logger.error(f'保存数据文件失败: {e}')

    def is_sent(self, topic_id: int) -> bool:
        """
        检查帖子是否已推送

        Args:
            topic_id: 帖子 ID

        Returns:
            True 表示已推送，False 表示未推送
        """
        return str(topic_id) in self.sent_topics

    def mark_as_sent(self, topic_id: int):
        """
        标记帖子为已推送

        Args:
            topic_id: 帖子 ID
        """
        timestamp = datetime.now().isoformat()
        self.sent_topics[str(topic_id)] = timestamp
        logger.debug(f'标记帖子 {topic_id} 为已推送')

    def get_sent_topic_ids(self) -> Set[int]:
        """
        获取所有已推送的帖子 ID 集合

        Returns:
            帖子 ID 集合
        """
        return {int(topic_id) for topic_id in self.sent_topics.keys()}

    def cleanup_old_records(self, max_records: int = 1000):
        """
        清理旧记录，保留最新的 N 条

        Args:
            max_records: 保留的最大记录数
        """
        if len(self.sent_topics) > max_records:
            # 按时间排序，保留最新的记录
            sorted_topics = sorted(
                self.sent_topics.items(),
                key=lambda x: x[1],
                reverse=True
            )
            self.sent_topics = dict(sorted_topics[:max_records])
            logger.info(f'清理旧记录，保留最新的 {max_records} 条')
            self.save()

    def get_stats(self) -> Dict:
        """
        获取统计信息

        Returns:
            统计信息字典
        """
        return {
            'total_sent': len(self.sent_topics),
            'file_path': self.file_path,
            'file_exists': os.path.exists(self.file_path)
        }
