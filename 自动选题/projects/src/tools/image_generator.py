"""
图像生成工具
"""
from langchain.tools import tool
from coze_coding_dev_sdk import ImageGenerationClient
from coze_coding_utils.runtime_ctx.context import new_context


@tool
def generate_image(prompt: str) -> str:
    """
    基于提示词生成图片
    
    Args:
        prompt: 图片描述提示词
        
    Returns:
        str: 生成的图片URL
    """
    ctx = new_context(method="generate")
    client = ImageGenerationClient(ctx=ctx)
    
    try:
        response = client.generate(
            prompt=prompt,
            size="2K",
            watermark=False
        )
        
        if response.success and response.image_urls:
            return response.image_urls[0]
        else:
            return f"图片生成失败: {response.error_messages}"
            
    except Exception as e:
        return f"图片生成失败: {str(e)}"
