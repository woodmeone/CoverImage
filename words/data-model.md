# 数据模型设计

> 开发方式：APIs驱动
> 本文档基于 api-design.md 生成

---

## 一、前端数据模型

### 1. AppState（应用状态）

```typescript
interface AppState {
  stage: Stage;
  ratio: Ratio | null;
  file: FileInfo | null;
  analysis: AnalysisResult | null;
  form: FormData | null;
  result: GenerateResult | null;
  error: AppError | null;
  loading: LoadingState;
}

type Stage = 
  | 'ratio_select'
  | 'file_upload'
  | 'parsing'
  | 'recommending'
  | 'form_edit'
  | 'generating'
  | 'preview'
  | 'error';

type Ratio = '4:3' | '3:4' | '1:1' | '16:9';
```

### 2. FileInfo（文件信息）

```typescript
interface FileInfo {
  name: string;
  type: FileType;
  size: number;
  content: string;
}

type FileType = 'script' | 'subtitle' | 'text';
```

### 3. AnalysisResult（解析结果）

```typescript
interface AnalysisResult {
  parsed: {
    theme: string;
    content_type: ContentType;
    emotion: Emotion;
    keywords: string[];
  };
  recommendation: Recommendation;
}

type ContentType = 'knowledge' | 'opinion' | 'vlog' | 'product' | 'story' | 'tech';
type Emotion = 'professional' | 'playful' | 'mysterious' | 'warm' | 'tech' | 'retro';
```

### 4. Recommendation（推荐参数）

```typescript
interface Recommendation {
  primary_copy: string;
  secondary_copy: string;
  template: TemplateType;
  color_scheme: string;
  typography: string;
  texture: string;
  subject_element: string;
}

type TemplateType = 'A' | 'B' | 'C' | 'D' | 'E';
```

### 5. FormData（表单数据）

```typescript
interface FormData {
  ratio: Ratio;
  primary_copy: string;
  secondary_copy: string;
  template: TemplateType;
  color_scheme: string;
  typography: string;
  texture: string;
  subject_element: string;
}
```

### 6. GenerateResult（生成结果）

```typescript
interface GenerateResult {
  image_url: string;
  prompt: string;
  simple_prompt: string;
  design_notes: string;
  timestamp: number;
}
```

---

## 二、后端数据模型

### 1. AnalyzerState（智能体1状态）

```python
from typing import TypedDict, List

class AnalyzerState(TypedDict):
    content: str
    file_type: str
    ratio: str
    theme: str
    content_type: str
    emotion: str
    keywords: List[str]
    recommendation: dict
```

### 2. PromptGenState（智能体2状态）

```python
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
    simple_prompt: str
```

### 3. UserProfile（用户档案 - 飞轮学习）

```python
from pydantic import BaseModel
from typing import Dict, List, Optional

class HistoryItem(BaseModel):
    timestamp: int
    ratio: str
    template: str
    color_scheme: str
    content_type: str
    theme: str
    primary_copy: str
    image_url: Optional[str] = None

class UserProfile(BaseModel):
    templates: Dict[str, int] = {}
    color_schemes: Dict[str, int] = {}
    content_types: Dict[str, int] = {}
    emotions: Dict[str, int] = {}
    history: List[HistoryItem] = []
    meta: dict = {
        "created_at": 0,
        "updated_at": 0,
        "total_generations": 0
    }
```

### 4. ApiConfig（API配置）

```python
class ApiConfig(BaseModel):
    base_url: str
    api_key: str
    platform: Optional[str] = None
    model: Optional[str] = None
```

---

## 三、枚举值定义

### Ratio（比例）

| 值 | 显示名称 | 尺寸映射 |
|----|---------|---------|
| 4:3 | 4:3 - 视频封面常用 | 1024x768 |
| 3:4 | 3:4 - 竖版封面 | 768x1024 |
| 1:1 | 1:1 - 方形封面 | 1024x1024 |
| 16:9 | 16:9 - 横版封面 | 1024x576 |

### ContentType（内容类型）

| 值 | 显示名称 | 推荐模板 |
|----|---------|---------|
| knowledge | 知识科普 | A 或 C |
| opinion | 观点评论 | C |
| vlog | Vlog生活 | B |
| product | 产品展示 | A |
| story | 情感故事 | A 或 D |
| tech | IT/科技 | E |

### Emotion（情感调性）

| 值 | 显示名称 | 推荐配色 |
|----|---------|---------|
| professional | 专业 | 暗夜金、午夜蓝 |
| playful | 活泼 | 暖阳橙、火焰红 |
| mysterious | 神秘 | 暗夜科技、赛博朋克 |
| warm | 温暖 | 暖阳橙、森林绿 |
| tech | 科技感 | 暗夜科技、纯净白 |
| retro | 复古 | 蒸汽波 |

### TemplateType（模板类型）

| 值 | 显示名称 | 适用场景 |
|----|---------|---------|
| A | 左图右文/上图下文 | 知识/解说/情感故事 |
| B | 上图下文/满版竖排 | Vlog/情感 |
| C | 大字报型 | 观点/金句 |
| D | 电影感型 | 故事/影视 |
| E | 暗色科技拼贴风 | IT/科技/游戏 |

---

## 四、数据校验规则

### 文件校验

```python
FILE_CONSTRAINTS = {
    "max_size": 10 * 1024 * 1024,  # 10MB
    "supported_extensions": [".md", ".txt", ".ass", ".srt"],
}
```

### 文案校验

```python
COPY_CONSTRAINTS = {
    "primary_copy": {"max_length": 8, "min_length": 1},
    "secondary_copy": {"max_length": 20, "min_length": 0},
    "subject_element": {"max_length": 50},
}
```

---

## 五、初始状态

```python
INITIAL_USER_PROFILE = {
    "templates": {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0},
    "color_schemes": {},
    "content_types": {},
    "emotions": {},
    "history": [],
    "meta": {
        "created_at": 0,
        "updated_at": 0,
        "total_generations": 0
    }
}
```
