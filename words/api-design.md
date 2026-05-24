# API 设计

> 基于 PRD.md 设计
> 开发方式：APIs驱动
> 技术栈：前端（HTML/CSS/JS）+ 后端（Python + FastAPI + langgraph）

---

## 一、后端API接口

### 1. POST /api/analyze — 智能体1：内容解析与参数推荐

**请求：**
```json
{
  "content": "string",           // 文件内容（文本）
  "file_name": "video.md",       // 文件名（可选）
  "file_type": "script",         // 文件类型：script | subtitle | text
  "ratio": "4:3"                 // 已选择的比例
}
```

**响应：**
```json
{
  "success": true,
  "data": {
    "parsed": {
      "theme": "AI技术科普",
      "content_type": "tech",
      "emotion": "tech",
      "keywords": ["AI", "技术", "未来"]
    },
    "recommendation": {
      "primary_copy": "AI会取代人类吗",
      "secondary_copy": "未来工作的新思考",
      "template": "E",
      "color_scheme": "dark_tech",
      "typography": "gothic_bold",
      "texture": "pixel_grid",
      "subject_element": "机器人角色，科技感"
    }
  }
}
```

**错误响应：**
```json
{
  "success": false,
  "error": {
    "code": "PARSE_FAILED",
    "message": "内容解析失败"
  }
}
```

---

### 2. POST /api/generate-prompt — 智能体2：Prompt生成

**请求：**
```json
{
  "ratio": "4:3",
  "primary_copy": "AI会取代人类吗",
  "secondary_copy": "未来工作的新思考",
  "template": "E",
  "color_scheme": "dark_tech",
  "typography": "gothic_bold",
  "texture": "pixel_grid",
  "subject_element": "机器人角色，科技感"
}
```

**响应：**
```json
{
  "success": true,
  "data": {
    "full_prompt": "COMPOSITION: ...\nSTYLE: ...\n...",
    "simple_prompt": "...",
    "modules": {
      "composition": "...",
      "style": "...",
      "subject": "...",
      "typography": "...",
      "color": "...",
      "texture": "..."
    },
    "design_notes": "暗色科技拼贴风，适合IT/科技类内容..."
  }
}
```

---

### 3. POST /api/generate-image — 调用生图API

**请求：**
```json
{
  "prompt": "string",           // 英文Prompt
  "ratio": "4:3",               // 比例
  "api_config": {               // API配置（可选，不传则使用默认）
    "base_url": "https://...",
    "api_key": "sk-...",
    "model": "dall-e-3"
  }
}
```

**响应：**
```json
{
  "success": true,
  "data": {
    "image_url": "https://...",
    "revised_prompt": "..."
  }
}
```

---

### 4. POST /api/update-profile — 更新飞轮学习数据

**请求：**
```json
{
  "template": "E",
  "color_scheme": "dark_tech",
  "content_type": "tech",
  "emotion": "tech",
  "theme": "AI技术科普",
  "primary_copy": "AI会取代人类吗",
  "satisfied": true
}
```

**响应：**
```json
{
  "success": true,
  "data": {
    "total_generations": 15,
    "top_template": "E",
    "top_color_scheme": "dark_tech"
  }
}
```

---

### 5. GET /api/profile — 获取用户档案

**响应：**
```json
{
  "success": true,
  "data": {
    "templates": { "A": 2, "B": 1, "C": 0, "D": 3, "E": 9 },
    "color_schemes": { "dark_tech": 8, "midnight_blue": 4 },
    "content_types": { "tech": 10, "knowledge": 5 },
    "history": [...]
  }
}
```

---

## 二、langgraph 智能体设计

### 智能体1：Analyzer Agent

```python
# backend/agents/analyzer.py

from langgraph.graph import StateGraph, END

class AnalyzerState(TypedDict):
    content: str
    file_type: str
    ratio: str
    theme: str
    content_type: str
    emotion: str
    keywords: list
    recommendation: dict

def parse_content(state):
    """解析内容，提取主题、关键词"""
    ...

def classify_content(state):
    """分类内容类型"""
    ...

def detect_emotion(state):
    """检测情感调性"""
    ...

def recommend_params(state):
    """推荐模板、配色、字体、材质"""
    ...

# 构建图
graph = StateGraph(AnalyzerState)
graph.add_node("parse", parse_content)
graph.add_node("classify", classify_content)
graph.add_node("emotion", detect_emotion)
graph.add_node("recommend", recommend_params)

graph.set_entry_point("parse")
graph.add_edge("parse", "classify")
graph.add_edge("classify", "emotion")
graph.add_edge("emotion", "recommend")
graph.add_edge("recommend", END)
```

### 智能体2：Prompt Generator Agent

```python
# backend/agents/prompt_generator.py

from langgraph.graph import StateGraph, END

class PromptGenState(TypedDict):
    ratio: str
    template: str
    color_scheme: str
    typography: str
    texture: str
    subject_element: str
    primary_copy: str
    secondary_copy: str
    modules: dict
    full_prompt: str

def load_template(state):
    """加载模板（从cover-prompt-forge）"""
    ...

def select_variant(state):
    """根据比例选择方向变体"""
    ...

def assemble_modules(state):
    """组装6模块Prompt"""
    ...

def generate_output(state):
    """生成完整输出"""
    ...

# 构建图
graph = StateGraph(PromptGenState)
graph.add_node("load", load_template)
graph.add_node("variant", select_variant)
graph.add_node("assemble", assemble_modules)
graph.add_node("output", generate_output)

graph.set_entry_point("load")
graph.add_edge("load", "variant")
graph.add_edge("variant", "assemble")
graph.add_edge("assemble", "output")
graph.add_edge("output", END)
```

---

## 三、前端调用接口

### fetchAnalyze(content, ratio)

```javascript
async function fetchAnalyze(content, fileName, fileType, ratio) {
  const response = await fetch('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content, file_name: fileName, file_type: fileType, ratio })
  });
  return response.json();
}
```

### fetchGeneratePrompt(formData)

```javascript
async function fetchGeneratePrompt(formData) {
  const response = await fetch('/api/generate-prompt', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
  });
  return response.json();
}
```

### fetchGenerateImage(prompt, ratio, apiConfig)

```javascript
async function fetchGenerateImage(prompt, ratio, apiConfig) {
  const response = await fetch('/api/generate-image', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, ratio, api_config: apiConfig })
  });
  return response.json();
}
```

---

## 四、错误码定义

| 错误码 | HTTP状态 | 说明 |
|--------|---------|------|
| PARSE_FAILED | 400 | 内容解析失败 |
| INVALID_RATIO | 400 | 无效的比例值 |
| INVALID_TEMPLATE | 400 | 无效的模板 |
| API_KEY_INVALID | 401 | API密钥无效 |
| API_URL_INVALID | 400 | API地址无效 |
| API_REQUEST_FAILED | 502 | 生图API请求失败 |
| API_TIMEOUT | 504 | 生图API超时 |
| INTERNAL_ERROR | 500 | 内部错误 |

---

## 五、通用规范

### 请求超时

| 接口 | 超时时间 |
|------|---------|
| /api/analyze | 30秒 |
| /api/generate-prompt | 10秒 |
| /api/generate-image | 60秒 |

### 响应格式

```json
// 成功
{ "success": true, "data": { ... } }

// 失败
{ "success": false, "error": { "code": "...", "message": "..." } }
```

### CORS配置

后端允许前端跨域访问：
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```
