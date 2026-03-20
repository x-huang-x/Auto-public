"""
话题搜集工具：搜索华裔少儿家长关注的话题
"""
from langchain.tools import tool
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.runtime_ctx.context import new_context


@tool
def search_topics() -> str:
    """
    搜索华裔少儿家长关注的热门话题
    
    这个工具会搜索关于华裔少儿教育的相关话题，包括：
    - 中西教育对比
    - 少儿中文学习
    - 家长焦虑与应对
    - 课外活动与兴趣培养
    - 心理健康与成长
    等家长关心的话题
    
    Returns:
        str: 搜索到的话题列表，包含标题、描述和来源
    """
    ctx = new_context(method="search.web")
    
    # 创建搜索客户端
    client = SearchClient(ctx=ctx)
    
    # 搜索华裔少儿家长关注的话题
    search_keywords = [
        "华裔少儿教育 热门话题",
        "海外中文教育 家长关注",
        "华裔家庭 教育痛点",
        "中西教育对比 少儿",
        "华裔家长 教育焦虑"
    ]
    
    all_topics = []
    
    for keyword in search_keywords:
        try:
            response = client.web_search(
                query=keyword,
                count=5,
                need_summary=True,
                time_range="1m"  # 搜索最近一个月的内容
            )
            
            if response.web_items:
                for item in response.web_items:
                    topic_info = {
                        "title": item.title,
                        "url": item.url,
                        "snippet": item.snippet,
                        "summary": item.summary,
                        "source": item.site_name,
                        "publish_time": item.publish_time
                    }
                    all_topics.append(topic_info)
        except Exception as e:
            # 如果某个关键词搜索失败，继续搜索下一个
            continue
    
    # 格式化返回结果
    if not all_topics:
        return "未搜索到相关话题，请稍后重试。"
    
    result = f"共搜索到 {len(all_topics)} 个华裔少儿家长关注的话题：\n\n"
    
    for i, topic in enumerate(all_topics[:10], 1):  # 只返回前10个话题
        result += f"## 话题 {i}\n"
        result += f"**标题**: {topic['title']}\n"
        result += f"**来源**: {topic['source']}\n"
        result += f"**摘要**: {topic['snippet']}\n"
        if topic['summary']:
            result += f"**AI总结**: {topic['summary']}\n"
        result += f"**链接**: {topic['url']}\n"
        result += "\n" + "-" * 80 + "\n\n"
    
    return result
