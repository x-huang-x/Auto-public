"""
定时任务调度器 - 每天17点自动生成并发布小红书内容
"""
import sys
import os
import logging
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from agents.agent import build_agent, get_content_generator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/work/logs/bypass/scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def generate_and_publish_content():
    """生成并发布小红书内容的完整流程"""
    logger.info("=" * 80)
    logger.info("开始执行定时任务：生成小红书内容")
    logger.info(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)
    
    try:
        # 步骤1：搜索话题
        logger.info("步骤1：搜索华裔少儿家长关注的话题...")
        from tools.topic_search_tool import search_topics
        topics_result = search_topics()
        logger.info(f"话题搜索完成，结果预览: {topics_result[:200]}...")
        
        # 步骤2：生成内容
        logger.info("步骤2：基于话题生成小红书内容...")
        generator = get_content_generator()
        
        # 简单的示例话题（实际应该从搜索结果中提取）
        sample_topic = "华裔少儿中文学习难点与解决方案"
        
        logger.info(f"使用话题: {sample_topic}")
        content_result = generator.generate_content(sample_topic)
        
        logger.info(f"内容生成完成:")
        logger.info(f"  标题: {content_result.get('title', 'N/A')}")
        logger.info(f"  正文长度: {len(content_result.get('content', ''))} 字")
        logger.info(f"  标签: {content_result.get('tags', 'N/A')}")
        
        # 步骤3：生成配图
        logger.info("步骤3：生成配图...")
        image_prompt = f"温馨的教育场景，{content_result.get('title', '')}，高清插画风格，色彩明亮温馨"
        image_url = generator.generate_image(image_prompt)
        logger.info(f"图片生成完成: {image_url}")
        
        # 步骤4：自动发布到小红书
        logger.info("步骤4：自动发布到小红书...")
        from tools.xiaohongshu_auto_publisher import publish_to_xiaohongshu_auto

        publish_result = publish_to_xiaohongshu_auto(
            title=content_result.get('title', ''),
            content=content_result.get('content', ''),
            image_url=image_url,
            tags=content_result.get('tags', '')
        )
        logger.info(f"发布结果: {publish_result}")

        # 如果自动发布失败，保存为文件备用
        if "自动发布功能需要图形界面支持" in publish_result or "失败" in publish_result:
            logger.info("自动发布不可用，保存为文件备用...")
            from tools.xiaohongshu_publisher import publish_xiaohongshu
            backup_result = publish_xiaohongshu(
                title=content_result.get('title', ''),
                content=content_result.get('content', ''),
                image_url=image_url,
                tags=content_result.get('tags', '')
            )
            logger.info(f"备用保存完成: {backup_result}")
        else:
            # 同时也保存一份文件作为备份
            from tools.xiaohongshu_publisher import publish_xiaohongshu
            backup_result = publish_xiaohongshu(
                title=content_result.get('title', ''),
                content=content_result.get('content', ''),
                image_url=image_url,
                tags=content_result.get('tags', '')
            )
            logger.info(f"备份保存完成: {backup_result}")
        
        logger.info("=" * 80)
        logger.info("定时任务执行成功！")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"定时任务执行失败: {str(e)}", exc_info=True)
        return False
    
    return True


def main():
    """主函数 - 启动定时任务调度器"""
    logger.info("正在启动小红书内容生成定时任务调度器...")
    logger.info("计划执行时间: 每天17:00")
    
    # 创建调度器
    scheduler = BlockingScheduler()
    
    # 添加定时任务 - 每天17点执行
    scheduler.add_job(
        generate_and_publish_content,
        'cron',
        hour=17,
        minute=0,
        id='xiaohongshu_publisher',
        name='小红书内容生成和发布',
        replace_existing=True
    )
    
    try:
        logger.info("调度器已启动，等待定时任务...")
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("调度器已停止")
        scheduler.shutdown()


if __name__ == "__main__":
    # 如果传入参数 "now"，立即执行一次
    if len(sys.argv) > 1 and sys.argv[1] == "now":
        logger.info("立即执行一次内容生成任务...")
        generate_and_publish_content()
    else:
        # 否则启动定时任务
        main()
