"""
Linux.do 新闻推送机器人 - 主程序
每30分钟检查一次"前沿快讯"板块，将新帖子推送到 Telegram
"""
import logging
import sys
from linuxdo_api import LinuxDoAPI
from storage import Storage
from notifier import TelegramNotifier
import config

# 配置日志
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('linuxdo_bot.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


def main():
    """主函数"""
    logger.info('=' * 60)
    logger.info('Linux.do 新闻推送机器人启动')
    logger.info('=' * 60)

    # 验证配置
    if not config.validate_config():
        logger.error('配置验证失败，程序退出')
        sys.exit(1)

    # 初始化模块
    api = LinuxDoAPI()
    storage = Storage()
    notifier = TelegramNotifier()

    # 发送测试消息（首次运行或配置要求）
    if config.SEND_TEST_MESSAGE:
        logger.info('发送测试消息...')
        if notifier.send_test_message():
            logger.info('✅ 测试消息发送成功')
        else:
            logger.error('❌ 测试消息发送失败，请检查 Telegram 配置')
            sys.exit(1)

    # 获取指定分类的最新帖子
    logger.info(f'开始获取"{config.LINUXDO_CATEGORY}"分类的最新帖子...')
    topics = api.get_category_latest_topics(
        category_name=config.LINUXDO_CATEGORY,
        limit=config.MAX_TOPICS_PER_RUN
    )

    if topics is None:
        logger.error('获取帖子列表失败')
        sys.exit(1)

    if not topics:
        logger.info('没有找到任何帖子')
        return

    # 过滤出未推送的帖子
    new_topics = [topic for topic in topics if not storage.is_sent(topic['id'])]

    if not new_topics:
        logger.info('没有新帖子需要推送')
        logger.info(f'当前已推送帖子数: {len(storage.sent_topics)}')
        return

    logger.info(f'发现 {len(new_topics)} 条新帖子')

    # 推送新帖子（逐条发送）
    success_count = 0
    for topic in new_topics:
        topic_id = topic['id']
        title = topic.get('title', '无标题')

        logger.info(f'推送帖子: [{topic_id}] {title}')

        message = notifier.format_topic_message(topic, config.LINUXDO_CATEGORY)
        if notifier.send_message(message):
            storage.mark_as_sent(topic_id)
            success_count += 1
            logger.info(f'✅ 成功推送: [{topic_id}] {title}')
        else:
            logger.warning(f'❌ 推送失败: [{topic_id}] {title}')

    # 保存已推送记录
    storage.save()

    # 清理旧记录（保留最新 1000 条）
    storage.cleanup_old_records(max_records=1000)

    # 输出统计信息
    logger.info('=' * 60)
    logger.info(f'本次运行完成')
    logger.info(f'  - 发现新帖子: {len(new_topics)} 条')
    logger.info(f'  - 成功推送: {success_count} 条')
    logger.info(f'  - 失败: {len(new_topics) - success_count} 条')
    logger.info(f'  - 总已推送记录: {len(storage.sent_topics)} 条')
    logger.info('=' * 60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info('\n用户中断程序')
        sys.exit(0)
    except Exception as e:
        logger.exception(f'程序运行出错: {e}')
        sys.exit(1)
