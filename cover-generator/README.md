# AI 封面生成器

基于双智能体架构的智能封面生成工具，支持多比例、多模板、多风格的封面自动生成。

## 核心特性

- **双智能体架构**：Analyzer Agent（内容分析）+ Prompt Generator Agent（Prompt生成）
- **LangGraph 流程编排**：可观测、可调试的智能体工作流
- **多比例支持**：4:3、3:4、1:1、16:9
- **5种模板**：A/B/C/D/E，覆盖图文、大字报、电影感、科技拼贴等风格
- **10种配色方案**：暗夜科技、暗夜金、午夜蓝、暖阳橙、纯净白、樱花粉、复古纸等
- **飞轮学习**：用户反馈自动优化推荐策略
- **前端配置**：无需环境变量，在界面直接配置 API

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | HTML + CSS + ES6 Modules |
| 后端 | Python + FastAPI |
| 智能体 | LangGraph + LLM API |
| 生图 | OpenAI 兼容 API |

## 快速开始

### 1. 安装依赖

```bash
cd cover-generator/backend
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python main.py
# 服务启动在 http://localhost:8001
```

### 3. 配置 API

打开浏览器访问 http://localhost:8001，点击右上角 **"API配置"**：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| LLM API 地址 | 智能体 LLM 服务 | `https://api.openai.com/v1` |
| LLM API Key | LLM 密钥 | `sk-xxx` |
| LLM 模型 | 模型名称 | `gpt-4o-mini` |
| 生图 API 地址 | 生图服务 | `https://api.openai.com/v1` |
| 生图 API Key | 生图密钥 | `sk-xxx` |
| 生图模型 | 模型名称 | `dall-e-3` |

### 4. 使用流程

```
选择比例 → 上传/粘贴内容 → 解析内容 → 编辑表单 → 生成封面 → 下载/反馈
```

## 项目结构

```
cover-generator/
├── index.html                    # 前端页面
├── styles/
│   └── main.css                  # 浅色极简风样式
├── js/
│   ├── app.js                    # 主应用（toast/重置/状态机）
│   ├── state.js                  # StateManager 状态管理
│   ├── api/
│   │   └── image-api.js          # API 调用层
│   ├── components/
│   │   ├── ratio-selector.js     # 比例选择器
│   │   ├── file-uploader.js      # 文件上传组件
│   │   ├── form-editor.js        # 表单编辑组件
│   │   ├── preview-panel.js      # 预览面板
│   │   └── api-config.js         # API 配置弹窗
│   └── utils/
│       ├── file-parser.js        # 文件解析
│       └── storage.js            # localStorage 封装
└── backend/
    ├── main.py                   # FastAPI 入口
    ├── requirements.txt          # Python 依赖
    ├── agents/
    │   ├── analyzer.py           # 智能体1：内容分析（LangGraph）
    │   └── prompt_generator.py   # 智能体2：Prompt生成（LangGraph）
    ├── api/
    │   ├── routes.py             # API 路由
    │   └── image_api.py          # 生图 API 对接
    ├── utils/
    │   ├── file_parser.py        # 文件解析器
    │   ├── profile_manager.py    # 飞轮学习
    │   └── llm_config.py         # LLM 配置管理
    └── tests/
        ├── test_analyzer.py      # Analyzer 测试（46个）
        └── test_prompt_generator.py  # PromptGenerator 测试（71个）
```

## LangGraph 智能体架构

### 智能体1：Analyzer Agent

内容分析与参数推荐，4节点流程：

```
┌─────────────────────────────────────────────────────────┐
│  parse ──► classify ──► emotion ──► recommend ──► END  │
│    ↓          ↓           ↓            ↓               │
│  解析内容   分类类型    检测情感     推荐参数           │
└─────────────────────────────────────────────────────────┘
```

**节点功能**：
- `parse`：提取主题、关键词
- `classify`：分类内容类型（tech/news/story/product/other）
- `emotion`：检测情感基调
- `recommend`：推荐模板、配色、字体、材质

### 智能体2：Prompt Generator Agent

Prompt 组装与优化，4节点流程：

```
┌───────────────────────────────────────────────────────┐
│  load ──► variant ──► assemble ──► output ──► END    │
│    ↓         ↓           ↓           ↓               │
│  加载模板  选择变体    组装模块    生成输出           │
└───────────────────────────────────────────────────────┘
```

**节点功能**：
- `load`：加载模板库
- `variant`：根据比例选择方向变体（4:3/3:4）
- `assemble`：组装6模块 Prompt（COMPOSITION + STYLE + SUBJECT + TYPOGRAPHY + COLOR + TEXTURE）
- `output`：生成简化版 Prompt 和设计说明

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/analyze` | 内容分析（智能体1） |
| POST | `/api/generate-prompt` | Prompt生成（智能体2） |
| POST | `/api/generate-image` | 生图API调用 |
| POST | `/api/config` | 保存LLM配置 |
| POST | `/api/update-profile` | 更新飞轮学习 |
| GET | `/api/profile` | 获取用户画像 |

## 模板与配色

### 5种模板

| 模板 | 风格 | 适用场景 |
|------|------|---------|
| A | 左图右文/上图下文 | 通用图文 |
| B | 上图下文/满版竖排 | 杂志感 |
| C | 大字报型 | 标题驱动 |
| D | 电影感型 | 影视/故事 |
| E | 暗色科技拼贴风 | 科技/AI |

### 10种配色

| 配色 | 色调 | 适用场景 |
|------|------|---------|
| dark_tech | 暗夜科技 | 科技/AI |
| midnight_gold | 暗夜金 | 高端/商务 |
| midnight_blue | 午夜蓝 | 专业/稳重 |
| warm_orange | 暖阳橙 | 活力/生活 |
| pure_white | 纯净白 | 产品/简约 |
| sakura_pink | 樱花粉 | 美妆/情感 |
| vintage_paper | 复古纸 | 文化/历史 |
| forest_green | 森林绿 | 自然/环保 |
| ocean_blue | 海洋蓝 | 旅行/探索 |
| sunset_gold | 日落金 | 温暖/回忆 |

## 飞轮学习

系统会记录用户的选择历史，自动优化推荐策略：

- 记录每次生成的模板、配色、内容类型
- 统计用户偏好
- 历史记录最多保留20条
- 支持满意/不满意反馈

## 支持的 LLM 服务

| 服务 | API 地址 | 模型示例 |
|------|---------|---------|
| OpenAI | `https://api.openai.com/v1` | gpt-4o-mini, gpt-4o |
| DeepSeek | `https://api.deepseek.com/v1` | deepseek-chat |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4` | glm-4-flash |
| 云雾 AI | `https://yunwu.ai/v1` | gpt-4o-mini |

## 开发

### 运行测试

```bash
cd backend
pytest tests/ -v
# 117 个测试
```

### 修改端口

编辑 `backend/main.py` 最后一行：

```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # 改为你需要的端口
```

## 许可证

MIT
