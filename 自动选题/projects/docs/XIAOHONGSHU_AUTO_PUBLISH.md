# 小红书自动发布使用指南

## 📌 功能说明

智能体现在支持自动发布到小红书平台！有两种发布模式：

### 模式一：自动发布（需要图形界面）

在支持图形界面的环境中，智能体会：
1. 自动打开浏览器
2. 导航到小红书创作者平台
3. 自动填写标题、正文、上传图片
4. 等待用户确认后发布

**适用环境：**
- 本地电脑（Windows/Mac/Linux）
- 云桌面
- 支持VNC的服务器
- 任何有图形界面的环境

### 模式二：手动发布（无图形界面）

在无图形界面的环境中（如当前云环境），智能体会：
1. 生成高质量内容（标题、正文、图片、标签）
2. 保存为JSON格式文件
3. 提供详细的手动发布指南

## 🚀 在图形界面环境中使用自动发布

### 步骤1：准备环境

确保您的环境支持：
- 图形界面（X11/GNOME/KDE等）
- Chrome浏览器
- Python 3.8+

### 步骤2：安装依赖

```bash
pip install selenium webdriver-manager
```

### 步骤3：首次使用

首次使用需要手动登录小红书：

```bash
python -m src.main
```

或使用定时任务立即执行：

```bash
python src/scheduler.py now
```

智能体会自动：
1. 打开Chrome浏览器
2. 导航到 `https://creator.xiaohongshu.com/publish/publish`
3. **暂停**，等待您手动登录
4. 登录成功后，按Enter键继续
5. 自动填写内容并上传图片
6. 等待您确认发布
7. 发布完成后按Enter键结束

### 步骤4：自动保存Cookie

首次登录成功后，您可以修改代码保存Cookie，实现后续完全自动化：

```python
# 在 xiaohongshu_auto_publisher.py 中添加
pickle.dump(driver.get_cookies(), open("cookies.pkl", "wb"))

# 下次使用时加载
cookies = pickle.load(open("cookies.pkl", "rb"))
for cookie in cookies:
    driver.add_cookie(cookie)
```

## 📋 在无图形界面环境中使用

当前环境（云服务器）不支持图形界面，智能体会自动降级为手动发布模式。

### 使用方式

```bash
# 启动智能体
python -m src.main

# 或定时执行
python src/scheduler.py now
```

智能体会生成内容并保存到：
```
/workspace/projects/assets/xiaohongshu/xiaohongshu_post_YYYYMMDD_HHMMSS.json
```

### 手动发布步骤

1. **打开JSON文件**
   ```bash
   cat assets/xiaohongshu/xiaohongshu_post_*.json
   ```

2. **复制内容**
   - 复制 `title` 字段作为笔记标题
   - 复制 `content` 字段作为正文
   - 复制 `tags` 字段作为标签
   - 保存 `image_url` 中的图片或直接使用URL

3. **在小红书App中发布**
   - 打开小红书App
   - 点击发布笔记
   - 粘贴标题和正文
   - 上传图片
   - 添加标签
   - 点击发布

## 🔧 高级配置

### 自定义浏览器选项

编辑 `src/tools/xiaohongshu_auto_publisher.py`，修改Chrome选项：

```python
chrome_options = Options()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--headless')  # 无头模式（不显示浏览器窗口）
chrome_options.add_argument('--window-size=1920,1080')
```

### 修改登录流程

如果您有自动登录方案（如保存的Cookie），可以修改 `run_automation` 函数：

```python
def run_automation(title: str, content: str, image_url: str, tags: str) -> str:
    # ... 省略前面的代码 ...

    # 自动加载Cookie
    cookies = load_cookies()  # 您的cookie加载逻辑
    for cookie in cookies:
        driver.add_cookie(cookie)

    # 刷新页面使Cookie生效
    driver.refresh()

    # ... 继续填写内容 ...
```

### 批量发布

您可以修改 `src/scheduler.py`，实现一次生成多篇内容：

```python
def generate_and_publish_multiple():
    """生成并发布多篇文章"""
    topics = [
        "华裔少儿中文学习",
        "中西教育对比",
        "华裔家长的育儿焦虑",
        "双语教育的方法"
    ]

    for topic in topics:
        # 为每个话题生成并发布
        # ...
```

## ⚠️ 注意事项

### 自动发布限制

1. **图形界面要求**：自动发布需要图形界面支持
2. **登录验证**：小红书可能有反爬虫机制，需要手动处理验证码
3. **频率限制**：不要过于频繁地发布，避免被平台限制

### 最佳实践

1. **首次使用**：先手动登录一次，保存Cookie
2. **内容审核**：自动发布前，手动检查内容质量
3. **发布时机**：选择用户活跃时间发布（如工作日晚上、周末）
4. **互动管理**：发布后及时回复评论，增加互动

## 📊 使用建议

### 定时发布

利用定时任务功能，在用户活跃时间自动发布：

```bash
# 编辑定时任务
# 每天18:00发布（用户下班后）
scheduler.add_job(
    generate_and_publish_content,
    'cron',
    hour=18,
    minute=0,
    id='xiaohongshu_publisher'
)
```

### 内容策略

- **周一-周五**：18:00-21:00（用户下班后）
- **周末**：10:00-12:00, 14:00-16:00（用户休闲时间）
- **节日前**：提前1-2天发布节日相关内容

## 🔗 相关资源

- 小红书创作者平台：https://creator.xiaohongshu.com/
- Selenium文档：https://selenium-python.readthedocs.io/
- ChromeDriver下载：https://chromedriver.chromium.org/

## 💬 常见问题

### Q: 为什么自动发布需要图形界面？

A: 小红书创作者平台使用复杂的JavaScript交互，需要真实浏览器环境。无头模式可能被平台识别为爬虫。

### Q: 如何实现完全自动化？

A: 您需要：
1. 首次手动登录并保存Cookie
2. 修改代码加载Cookie实现自动登录
3. 在有图形界面的环境中运行

### Q: 当前云环境能用自动发布吗？

A: 不能。当前环境是无图形界面的云服务器，只能使用手动发布模式。建议在本地电脑或云桌面中使用自动发布功能。

### Q: 如何避免被小红书封号？

A: 建议：
1. 不要过于频繁发布（每天1-2篇即可）
2. 发布间隔不少于2小时
3. 内容要有真实价值，避免纯营销
4. 发布后积极互动，增加账号活跃度

---

如有其他问题，请查看代码注释或联系技术支持。
