# F-001: 项目脚手架

> 基于 data-model.md + api-design.md 拆分
> 预计工时：0.5小时

## 基本信息
- status: pending
- category: config
- priority: P0
- complexity: simple
- depends: []
- 审查上限: 1 轮
- auditor_status: pending
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 创建项目目录结构（frontend/ + backend/）
- 初始化 Python 虚拟环境和依赖
- 初始化前端静态文件结构
- 创建启动脚本 start.sh

### 目录结构
```
cover-generator/
├── frontend/
│   ├── index.html
│   ├── styles/
│   │   └── main.css
│   └── scripts/
│       ├── app.js
│       ├── api.js
│       └── components/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── analyzer.py
│   │   └── prompt_generator.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   └── utils/
│       ├── __init__.py
│       └── profile.py
├── start.sh
└── README.md
```

### 验收标准
- [ ] 目录结构创建完成
- [ ] backend/requirements.txt 包含：fastapi, uvicorn, langgraph, pydantic, httpx
- [ ] start.sh 可执行，能同时启动前后端
- [ ] README.md 包含启动说明

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
