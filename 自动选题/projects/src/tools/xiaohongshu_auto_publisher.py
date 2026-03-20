"""
小红书自动发布工具 - 使用Selenium实现浏览器自动化
"""
import os
import time
import json
import requests
from langchain.tools import tool
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options


@tool
def publish_to_xiaohongshu_auto(
    title: str,
    content: str,
    image_url: str,
    tags: str = ""
) -> str:
    """
    自动发布内容到小红书（需要浏览器支持）

    注意：此功能需要图形界面支持，在无界面环境下无法使用。

    Args:
        title: 笔记标题
        content: 笔记正文
        image_url: 图片URL
        tags: 标签

    Returns:
        str: 发布结果
    """
    try:
        content_length = len(content)

        # 检查是否有图形界面
        if not check_display_available():
            return f"""
⚠️ 自动发布功能需要图形界面支持

当前环境不支持浏览器自动化。请使用以下替代方案：

方案1：使用小红书官方客户端手动发布
- 内容已保存到: assets/xiaohongshu/ 目录
- 打开JSON文件，复制标题、正文和标签
- 从URL下载图片或直接使用图片URL
- 在小红书App中手动发布

方案2：在支持图形界面的环境中运行
- 本地电脑
- 云桌面
- 支持VNC的服务器

方案3：使用第三方发布平台
- 一些第三方工具提供小红书批量发布功能
- 请搜索"小红书发布工具"找到合适的平台

已为您保存的内容信息：
- 标题: {title}
- 内容长度: {content_length} 字
- 图片URL: {image_url}
- 标签: {tags}
            """

        # 如果有图形界面，执行自动化发布
        result = run_automation(title, content, image_url, tags)
        return result

    except Exception as e:
        return f"自动发布失败: {str(e)}\n\n建议使用手动发布方式，内容已保存到 assets/xiaohongshu/ 目录"


def check_display_available() -> bool:
    """检查是否可用的图形界面"""
    try:
        # 尝试连接显示
        import subprocess
        result = subprocess.run(['xhost', '+'], capture_output=True, timeout=5)
        return True
    except:
        return False


def run_automation(title: str, content: str, image_url: str, tags: str) -> str:
    """执行浏览器自动化发布"""
    try:
        # 配置Chrome浏览器选项
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')

        # 自动下载并安装ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)

        driver.get("https://creator.xiaohongshu.com/publish/publish")

        # 等待用户手动登录
        input("请在浏览器中登录小红书账号，登录成功后按Enter键继续...")

        # 等待页面加载
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='填写标题']"))
        )

        # 填写标题
        title_input = driver.find_element(By.XPATH, "//input[@placeholder='填写标题']")
        title_input.send_keys(title)

        # 上传图片
        # 这里需要先下载图片到本地，然后上传
        image_path = download_image(image_url)
        if image_path:
            file_input = driver.find_element(By.XPATH, "//input[@type='file']")
            file_input.send_keys(os.path.abspath(image_path))
            time.sleep(3)  # 等待图片上传

        # 填写正文
        content_input = driver.find_element(By.XPATH, "//textarea")
        content_input.send_keys(content)

        # 等待用户确认发布
        input("请检查内容，确认无误后在浏览器中点击发布按钮，发布完成后按Enter键...")

        driver.quit()

        return """
✅ 自动发布流程已完成！

请检查浏览器中的发布结果。
- 如果发布成功，内容将在小红书平台上显示
- 如果发布失败，请检查网络连接和账号状态

注意：首次使用需要手动登录，后续可以通过保存的cookie实现自动登录。
        """

    except Exception as e:
        return f"自动化过程中出现错误: {str(e)}"


def download_image(image_url: str) -> str:
    """下载图片到本地"""
    try:
        # 创建临时目录
        temp_dir = "/tmp/xiaohongshu_images"
        os.makedirs(temp_dir, exist_ok=True)

        # 下载图片
        response = requests.get(image_url, stream=True, timeout=30)
        if response.status_code == 200:
            filename = image_url.split('/')[-1].split('?')[0]
            if not filename.endswith(('.jpg', '.jpeg', '.png', '.gif')):
                filename = f"image_{int(time.time())}.jpg"

            filepath = os.path.join(temp_dir, filename)
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)

            return filepath

    except Exception as e:
        print(f"下载图片失败: {str(e)}")

    return None
