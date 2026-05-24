# F-008: 智能体2（Prompt Generator Agent）

> 基于 api-design.md + cover-prompt-forge SKILL.md 设计
> 预计工时：3小时

## 基本信息
- status: built
- category: api
- priority: P0
- complexity: complex
- depends: [F-002, F-007]
- 审查上限: 3 轮
- auditor_status: pending
- auditor_rounds: 2
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 使用 langgraph 构建 Prompt 生成流程
- 4个节点：load → variant → assemble → output
- 读取 cover-prompt-forge/references/templates.md
- 根据 ratio 选择方向变体（[4:3变体] 或 [3:4变体]）
- 组装 6 模块 Prompt

### langgraph 流程
```python
# backend/agents/prompt_generator.py

from langgraph.graph import StateGraph, END

graph = StateGraph(PromptGenState)
graph.add_node("load", load_template)      # 加载模板
graph.add_node("variant", select_variant)  # 选择方向变体
graph.add_node("assemble", assemble_modules) # 组装6模块
graph.add_node("output", generate_output)  # 生成输出

graph.set_entry_point("load")
graph.add_edge("load", "variant")
graph.add_edge("variant", "assemble")
graph.add_edge("assemble", "output")
graph.add_edge("output", END)
```

### Prompt 组装公式
```
COMPOSITION:  [模板.ratio变体.COMPOSITION段落]
STYLE:        [模板.共享层.STYLE段落]
SUBJECT:      [模板.共享层.SUBJECT段落]
TYPOGRAPHY:   [模板.ratio变体.TYPOGRAPHY段落]
COLOR:        [模板.共享层.COLOR段落]
TEXTURE:      [模板.共享层.TEXTURE段落]
```

### 方向变体隔离
- ratio=4:3 → 使用 [4:3变体] COMPOSITION + TYPOGRAPHY
- ratio=3:4 → 使用 [3:4变体] COMPOSITION + TYPOGRAPHY
- STYLE/SUBJECT/COLOR/TEXTURE 从共享层引用

### 验收标准
- [ ] langgraph 流程可正常执行
- [ ] 能正确加载模板库
- [ ] 能根据 ratio 选择正确的方向变体
- [ ] 生成的 Prompt 包含 6 个模块
- [ ] 模块之间无交叉污染
- [ ] API 接口 POST /api/generate-prompt 可调用

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
