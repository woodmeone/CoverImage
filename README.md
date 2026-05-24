# CoverImage - 视频封面生成器

一个智能视频封面生成工具，支持多种比例、多种模板，通过 AI 自动生成专业级封面设计。

## ✨ 功能特性

- **多比例支持** - 4:3 (横版/B站抖音)、3:4 (竖版/小红书)、1:1 (方形/全平台)、16:9 (宽屏/YouTube)
- **智能分析** - 上传文件或粘贴文本，AI 自动提取主题、情感、内容类型
- **多种模板** - 5 种专业模板风格，7 种配色方案
- **直接对接** - 前端直接调用生图 API，无需后端中转
- **多 API 支持** - 兼容 OpenAI、Gemini、RunningHub 等多种生图 API

## 🚀 快速开始

### 前端使用

1. 打开 `cover-generator/index.html`
2. 选择封面比例
3. 上传文件或粘贴文本内容
4. 点击「解析内容」→ AI 自动分析并推荐设计
5. 编辑表单（可调整模板、配色、字体等）
6. 点击「生成封面」

### 后端服务（可选）

```bash
cd cover-generator/backend
pip install -r requirements.txt
python main.py
```

后端服务运行在 `http://127.0.0.1:8001`，提供：
- `/api/analyze` - 内容分析
- `/api/generate-prompt` - Prompt 生成
- `/api/update-profile` - 用户偏好学习

## ⚙️ 配置

### API 配置

点击右上角「API配置」按钮，填写：

| 配置项 | 说明 |
|--------|------|
| LLM API 地址 | 如 `https://api.openai.com/v1` |
| LLM API Key | 用于内容分析和 Prompt 生成 |
| 生图 API 地址 | 如 `https://api.openai.com/v1` |
| 生图 API Key | 用于生成封面图片 |

### 后端配置

复制示例配置并填入真实密钥：

```bash
cp cover-generator/backend/data/llm_config.example.json cover-generator/backend/data/llm_config.json
```

编辑 `llm_config.json`：

```json
{
  "llm_base_url": "https://api.openai.com",
  "llm_api_key": "your-api-key-here",
  "llm_model": "gpt-4o-mini"
}
```

## 📁 项目结构

```
CoverImage/
├── cover-generator/           # 封面生成器主项目
│   ├── backend/               # FastAPI 后端
│   │   ├── agents/            # AI Agent（分析器、Prompt生成器）
│   │   ├── api/               # API 路由
│   │   ├── utils/             # 工具函数
│   │   └── data/              # 配置数据
│   ├── js/                    # 前端 JS
│   │   ├── components/        # UI 组件
│   │   ├── api/               # API 调用
│   │   └── utils/             # 工具函数
│   ├── styles/                # 样式
│   └── index.html             # 入口页面
├── unified_studio.html        # 统一工作室（多功能工具）
├── cover-prompt-forge/        # Prompt 锻造技能
└── skills/                    # Trae Agent 技能库
```

## 🎨 模板与配色

### 模板风格

| 模板 | 说明 |
|------|------|
| A | 左图右文 / 上图下文 |
| B | 上图下文 / 满版竖排 |
| C | 大字报型 |
| D | 电影感型 |
| E | 暗色科技拼贴风 |

### 配色方案

| 配色 | 适用场景 |
|------|----------|
| 暗夜科技 | 科技、编程、极客 |
| 暗夜金 | 高端、商务、质感 |
| 午夜蓝 | 专业、稳重、可信 |
| 暖阳橙 | 活力、温暖、亲切 |
| 纯净白 | 简约、清新、文艺 |
| 樱花粉 | 美妆、生活、女性向 |
| 复古纸 | 怀旧、手工、文艺 |

## 🔧 技术栈

- **前端**: 原生 JavaScript (ES6+), CSS3
- **后端**: Python 3.13, FastAPI, httpx
- **AI**: OpenAI API 兼容接口

## 📝 开发

### 运行测试

```bash
cd cover-generator/backend
pytest
```

### 本地开发

前端直接打开 `index.html` 即可，无需构建。

后端开发：

```bash
cd cover-generator/backend
python main.py  # 开发模式，自动重载
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔒 安全提示

- **请勿** 将 `llm_config.json` 提交到版本控制
- API Key 仅存储在本地浏览器或本地配置文件中
- 建议使用环境变量管理敏感信息
