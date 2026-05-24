# F-007: 智能体1（Analyzer Agent）

> 基于 api-design.md + cover-prompt-forge SKILL.md 设计
> 预计工时：3小时

## 基本信息
- status: built
- category: api
- priority: P0
- complexity: complex
- depends: [F-002, F-004]
- 审查上限: 3 轮
- auditor_status: passed
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 使用 langgraph 构建分析流程
- 4个节点：parse → classify → emotion → recommend
- 读取 cover-prompt-forge/references/ 获取推荐资源
- 调用 LLM 进行内容分析

### langgraph 流程
```python
# backend/agents/analyzer.py

from langgraph.graph import StateGraph, END

graph = StateGraph(AnalyzerState)
graph.add_node("parse", parse_content)      # 提取主题、关键词
graph.add_node("classify", classify_content) # 分类内容类型
graph.add_node("emotion", detect_emotion)    # 检测情感调性
graph.add_node("recommend", recommend_params) # 推荐参数

graph.set_entry_point("parse")
graph.add_edge("parse", "classify")
graph.add_edge("classify", "emotion")
graph.add_edge("emotion", "recommend")
graph.add_edge("recommend", END)
```

### 推荐逻辑
| 内容类型 | 推荐模板 | 情感调性 | 推荐配色 |
|---------|---------|---------|---------|
| tech | E | tech | dark_tech |
| knowledge | A/C | professional | midnight_gold |
| opinion | C | professional | midnight_gold |
| vlog | B | warm | warm_orange |
| story | A/D | warm | warm_orange |
| product | A | professional | pure_white |

### 验收标准
- [ ] langgraph 流程可正常执行
- [ ] 能正确提取主题和关键词
- [ ] 能正确分类内容类型
- [ ] 能正确检测情感调性
- [ ] 推荐参数符合推荐逻辑表
- [ ] API 接口 POST /api/analyze 可调用

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
