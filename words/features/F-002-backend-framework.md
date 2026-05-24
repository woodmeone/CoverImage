# F-002: 后端基础框架

> 基于 api-design.md 设计
> 预计工时：1小时

## 基本信息
- status: pending
- category: api
- priority: P0
- complexity: simple
- depends: [F-001]
- 审查上限: 2 轮
- auditor_status: pending
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- FastAPI 应用初始化
- CORS 配置（允许前端跨域）
- 统一响应格式封装
- 错误处理中间件
- API 路由注册

### 关键代码
```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router

app = FastAPI(title="Cover Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
```

### 验收标准
- [ ] FastAPI 应用可启动（uvicorn backend.main:app）
- [ ] 访问 /docs 显示 Swagger 文档
- [ ] CORS 配置正确，前端可跨域请求
- [ ] 统一响应格式：{ "success": true/false, "data": {...}, "error": {...} }

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
