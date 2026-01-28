"""
Linux.do API 封装模块
基于 Discourse API 实现数据获取
"""
import requests
import time
import logging
from typing import List, Dict, Optional
import config

logger = logging.getLogger(__name__)


class LinuxDoAPI:
    """Linux.do API 客户端"""

    def __init__(self):
        self.base_url = config.LINUXDO_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': config.USER_AGENT,
            'Accept': 'application/json'
        })
        self.request_interval = config.REQUEST_INTERVAL
        self.last_request_time = 0

    def _wait_for_rate_limit(self):
        """等待以遵守频率限制"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.request_interval:
            wait_time = self.request_interval - elapsed
            logger.debug(f'等待 {wait_time:.2f} 秒以遵守频率限制')
            time.sleep(wait_time)
        self.last_request_time = time.time()

    def _make_request(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """
        发送 HTTP 请求，带重试和错误处理

        Args:
            url: 请求 URL
            max_retries: 最大重试次数

        Returns:
            JSON 响应数据，失败返回 None
        """
        self._wait_for_rate_limit()

        for attempt in range(max_retries):
            try:
                logger.debug(f'请求: {url} (尝试 {attempt + 1}/{max_retries})')
                response = self.session.get(url, timeout=10)

                # 处理频率限制
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    logger.warning(f'触发频率限制，等待 {retry_after} 秒')
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()
                return response.json()

            except requests.exceptions.RequestException as e:
                logger.error(f'请求失败 (尝试 {attempt + 1}/{max_retries}): {e}')
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 指数退避
                    logger.info(f'等待 {wait_time} 秒后重试')
                    time.sleep(wait_time)
                else:
                    logger.error(f'请求最终失败: {url}')
                    return None

        return None

    def get_categories(self) -> Optional[List[Dict]]:
        """
        获取所有分类列表

        Returns:
            分类列表，每个分类包含 id, name, slug 等信息
        """
        url = f'{self.base_url}/categories.json'
        data = self._make_request(url)

        if data and 'category_list' in data:
            categories = data['category_list']['categories']
            logger.info(f'成功获取 {len(categories)} 个分类')
            return categories

        logger.error('获取分类列表失败')
        return None

    def find_category_by_name(self, category_name: str) -> Optional[Dict]:
        """
        根据分类名称查找分类

        Args:
            category_name: 分类名称（如 "前沿快讯"）

        Returns:
            分类信息字典，未找到返回 None
        """
        categories = self.get_categories()
        if not categories:
            return None

        for category in categories:
            if category.get('name') == category_name:
                logger.info(f'找到分类: {category_name} (ID: {category["id"]})')
                return category

        logger.warning(f'未找到分类: {category_name}')
        logger.info('可用分类列表:')
        for cat in categories[:10]:  # 只显示前10个
            logger.info(f'  - {cat.get("name")} (ID: {cat.get("id")})')

        return None

    def get_latest_topics(self, category_id: int, limit: int = 30) -> Optional[List[Dict]]:
        """
        获取指定分类的最新话题

        Args:
            category_id: 分类 ID
            limit: 获取数量限制

        Returns:
            话题列表，每个话题包含 id, title, created_at 等信息
        """
        url = f'{self.base_url}/c/{category_id}/l/latest.json'
        data = self._make_request(url)

        if data and 'topic_list' in data:
            topics = data['topic_list']['topics'][:limit]
            logger.info(f'成功获取 {len(topics)} 个话题')
            return topics

        logger.error(f'获取分类 {category_id} 的话题列表失败')
        return None

    def get_category_latest_topics(self, category_name: str, limit: int = 30) -> Optional[List[Dict]]:
        """
        根据分类名称获取最新话题（便捷方法）

        Args:
            category_name: 分类名称
            limit: 获取数量限制

        Returns:
            话题列表
        """
        category = self.find_category_by_name(category_name)
        if not category:
            return None

        return self.get_latest_topics(category['id'], limit)

    def format_topic_url(self, topic_id: int, slug: str = '') -> str:
        """
        格式化话题 URL

        Args:
            topic_id: 话题 ID
            slug: 话题 slug（可选）

        Returns:
            完整的话题 URL
        """
        if slug:
            return f'{self.base_url}/t/{slug}/{topic_id}'
        return f'{self.base_url}/t/{topic_id}'
