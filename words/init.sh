#!/bin/bash

# Cover Generator - 项目初始化脚本
# 用法：./init.sh

set -e

echo "=========================================="
echo "  Cover Generator - 项目初始化"
echo "=========================================="

# 创建项目目录结构
echo ""
echo "[1/4] 创建目录结构..."

mkdir -p cover-generator/frontend/styles
mkdir -p cover-generator/frontend/scripts/components
mkdir -p cover-generator/backend/agents
mkdir -p cover-generator/backend/api
mkdir -p cover-generator/backend/utils

echo "  ✓ 目录结构创建完成"

# 创建后端文件
echo ""
echo "[2/4] 创建后端文件..."

# requirements.txt
cat > cover-generator/backend/requirements.txt << 'EOF'
fastapi>=0.100.0
uvicorn>=0.23.0
langgraph>=0.0.20
pydantic>=2.0.0
httpx>=0.24.0
python-multipart>=0.0.6
EOF

# main.py
cat > cover-generator/backend/main.py << 'EOF'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.routes import router

app = FastAPI(title="Cover Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

# 静态文件服务
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
EOF

# agents/__init__.py
touch cover-generator/backend/agents/__init__.py

# api/__init__.py
touch cover-generator/backend/api/__init__.py

# utils/__init__.py
touch cover-generator/backend/utils/__init__.py

echo "  ✓ 后端文件创建完成"

# 创建前端文件
echo ""
echo "[3/4] 创建前端文件..."

# index.html
cat > cover-generator/frontend/index.html << 'EOF'
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>视频封面生成器</title>
    <link rel="stylesheet" href="styles/main.css">
</head>
<body>
    <div id="app">
        <header class="header">
            <div class="logo">封面生成器</div>
            <button id="api-config-btn" class="ghost-btn">API配置</button>
        </header>
        <main class="main-content">
            <aside class="control-panel">
                <!-- 比例选择器 -->
                <section id="ratio-section" class="section">
                    <h3>选择比例</h3>
                    <div class="ratio-options">
                        <button data-ratio="4:3" class="ratio-btn">4:3</button>
                        <button data-ratio="3:4" class="ratio-btn">3:4</button>
                        <button data-ratio="1:1" class="ratio-btn">1:1</button>
                        <button data-ratio="16:9" class="ratio-btn">16:9</button>
                    </div>
                </section>
                <!-- 文件上传区 -->
                <section id="upload-section" class="section disabled">
                    <h3>上传文件</h3>
                    <div class="upload-area">
                        <input type="file" id="file-input" accept=".md,.txt,.ass,.srt">
                        <div class="paste-area">
                            <textarea id="paste-input" placeholder="或直接粘贴文本..."></textarea>
                        </div>
                    </div>
                </section>
                <!-- 表单编辑区 -->
                <section id="form-section" class="section disabled">
                    <h3>编辑封面</h3>
                    <div class="form-group">
                        <label>一级文案</label>
                        <input type="text" id="primary-copy" maxlength="8">
                    </div>
                    <div class="form-group">
                        <label>二级文案</label>
                        <input type="text" id="secondary-copy" maxlength="20">
                    </div>
                    <div class="form-group">
                        <label>模板</label>
                        <select id="template-select"></select>
                    </div>
                    <div class="form-group">
                        <label>配色</label>
                        <select id="color-select"></select>
                    </div>
                    <div class="form-group">
                        <label>字体</label>
                        <select id="typography-select"></select>
                    </div>
                    <div class="form-group">
                        <label>材质</label>
                        <select id="texture-select"></select>
                    </div>
                    <div class="form-group">
                        <label>主体元素</label>
                        <input type="text" id="subject-element" maxlength="50">
                    </div>
                </section>
                <!-- 操作按钮 -->
                <section id="action-section" class="section disabled">
                    <button id="generate-btn" class="primary-btn">生成封面</button>
                    <button id="reset-btn" class="ghost-btn">重置</button>
                </section>
            </aside>
            <div class="preview-panel">
                <div id="preview-placeholder" class="placeholder">
                    <p>选择比例并上传文件后生成封面</p>
                </div>
                <div id="preview-content" class="preview-content hidden">
                    <img id="preview-image" src="" alt="封面预览">
                    <div class="preview-actions">
                        <button id="open-new-tab-btn" class="ghost-btn">新标签页预览</button>
                        <button id="download-btn" class="primary-btn">下载图片</button>
                    </div>
                </div>
            </div>
        </main>
        <div id="toast" class="toast hidden"></div>
    </div>
    <script src="scripts/api.js"></script>
    <script src="scripts/app.js"></script>
</body>
</html>
EOF

# main.css
cat > cover-generator/frontend/styles/main.css << 'EOF'
:root {
    --bg-primary: #ffffff;
    --bg-secondary: #f5f5f7;
    --text-primary: #1d1d1f;
    --text-secondary: #86868b;
    --accent: #007aff;
    --border: #e5e5e5;
    --shadow: rgba(0, 0, 0, 0.1);
    --success: #34c759;
    --error: #ff3b30;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg-secondary);
    color: var(--text-primary);
}

#app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

.header {
    background: var(--bg-primary);
    padding: 16px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
}

.logo {
    font-size: 20px;
    font-weight: 600;
}

.main-content {
    flex: 1;
    display: flex;
    padding: 24px;
    gap: 24px;
}

.control-panel {
    width: 460px;
    background: var(--bg-primary);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px var(--shadow);
}

.preview-panel {
    flex: 1;
    background: var(--bg-primary);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px var(--shadow);
    display: flex;
    align-items: center;
    justify-content: center;
}

.section {
    margin-bottom: 24px;
}

.section.disabled {
    opacity: 0.5;
    pointer-events: none;
}

.section h3 {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: 12px;
}

.ratio-options {
    display: flex;
    gap: 8px;
}

.ratio-btn {
    flex: 1;
    padding: 12px;
    border: 2px solid var(--border);
    border-radius: 8px;
    background: var(--bg-primary);
    cursor: pointer;
    transition: all 0.2s;
}

.ratio-btn:hover {
    border-color: var(--accent);
}

.ratio-btn.active {
    border-color: var(--accent);
    background: var(--accent);
    color: white;
}

.form-group {
    margin-bottom: 16px;
}

.form-group label {
    display: block;
    font-size: 14px;
    margin-bottom: 8px;
}

.form-group input,
.form-group select,
.form-group textarea {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 14px;
}

.primary-btn {
    width: 100%;
    padding: 14px;
    background: var(--accent);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 16px;
    cursor: pointer;
}

.ghost-btn {
    padding: 10px 16px;
    background: transparent;
    border: 1px solid var(--border);
    border-radius: 6px;
    cursor: pointer;
}

.toast {
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    padding: 12px 24px;
    background: var(--text-primary);
    color: white;
    border-radius: 8px;
    z-index: 1000;
}

.toast.success {
    background: var(--success);
}

.toast.error {
    background: var(--error);
}

.hidden {
    display: none !important;
}
EOF

echo "  ✓ 前端文件创建完成"

# 创建启动脚本
echo ""
echo "[4/4] 创建启动脚本..."

cat > cover-generator/start.sh << 'EOF'
#!/bin/bash

echo "启动 Cover Generator..."

# 启动后端
cd backend
python -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate
pip install -r requirements.txt -q

echo "后端启动在 http://localhost:8000"
python main.py
EOF

chmod +x cover-generator/start.sh

echo "  ✓ 启动脚本创建完成"

# 创建 README
cat > cover-generator/README.md << 'EOF'
# Cover Generator - 视频封面生成器

基于 langgraph 智能体的视频封面生成工具。

## 快速开始

```bash
cd cover-generator
./start.sh
```

访问 http://localhost:8000

## 技术栈

- 前端：HTML/CSS/JS
- 后端：Python + FastAPI + langgraph
- 智能体：Analyzer Agent + Prompt Generator Agent

## 功能

1. 选择封面比例（4:3 / 3:4 / 1:1 / 16:9）
2. 上传脚本/字幕文件
3. 智能推荐文案和风格参数
4. 生成封面图片
5. 飞轮学习优化推荐
EOF

echo ""
echo "=========================================="
echo "  ✓ 项目初始化完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "  cd cover-generator"
echo "  ./start.sh"
echo ""
