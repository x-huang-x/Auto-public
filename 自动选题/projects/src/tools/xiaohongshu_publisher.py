"""
小红书内容发布工具
"""
import os
import json
from datetime import datetime
from langchain.tools import tool


@tool
def publish_xiaohongshu(
    title: str,
    content: str,
    image_url: str,
    tags: str = ""
) -> str:
    """
    将小红书内容保存到文件，用于后续发布
    
    Args:
        title: 小红书笔记标题
        content: 笔记正文内容
        image_url: 主图URL
        tags: 标签，用空格分隔
        
    Returns:
        str: 保存结果，包括文件路径和内容摘要
    """
    # 获取工作空间路径
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    output_dir = os.path.join(workspace_path, "assets", "xiaohongshu")
    
    # 确保目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成文件名（使用时间戳）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"xiaohongshu_post_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)
    
    # 构建发布内容
    post_data = {
        "title": title,
        "content": content,
        "image_url": image_url,
        "tags": tags,
        "created_at": datetime.now().isoformat(),
        "status": "ready_to_publish"
    }
    
    # 保存到文件
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(post_data, f, ensure_ascii=False, indent=2)
        
        result = f"小红书内容已保存到文件：{filepath}\n\n"
        result += f"**标题**: {title}\n"
        result += f"**内容长度**: {len(content)} 字\n"
        result += f"**图片URL**: {image_url}\n"
        result += f"**标签**: {tags}\n"
        result += f"\n注意：由于小红书没有公开API，请您手动复制内容到小红书发布。\n"
        result += f"文件JSON格式可以直接读取，便于后续处理。"
        
        return result
        
    except Exception as e:
        return f"保存失败: {str(e)}"


@tool
def get_xiaohongshu_content_summary() -> str:
    """
    获取已准备发布的小红书内容摘要
    
    Returns:
        str: 已准备发布的内容列表
    """
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    output_dir = os.path.join(workspace_path, "assets", "xiaohongshu")
    
    if not os.path.exists(output_dir):
        return "暂无已准备发布的内容"
    
    # 获取所有JSON文件
    files = [f for f in os.listdir(output_dir) if f.endswith('.json')]
    
    if not files:
        return "暂无已准备发布的内容"
    
    # 按时间倒序排列
    files.sort(reverse=True)
    
    result = f"共有 {len(files)} 个已准备发布的内容：\n\n"
    
    for i, filename in enumerate(files[:5], 1):  # 只显示最近5个
        filepath = os.path.join(output_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            result += f"{i}. **{data.get('title', '无标题')}**\n"
            result += f"   创建时间: {data.get('created_at', '未知')}\n"
            result += f"   内容长度: {len(data.get('content', ''))} 字\n"
            result += f"   标签: {data.get('tags', '无')}\n"
            result += f"   文件: {filepath}\n\n"
            
        except Exception as e:
            result += f"{i}. 读取失败: {filename} - {str(e)}\n\n"
    
    return result
