# {模块名}

> 基于 data-model.md + api-design.md 拆分
> 每个Feature 1-2小时可完成

## F-XXX: {标题}
- status: pending           ← 状态机：pending → building → built → audited → done
- category: data_model | api | ui | config | docs | test
- priority: P0 | P1 | P2
- complexity: simple | medium | complex
- depends: []
- 审查上限: 1 | 2 | 3 轮
- auditor_status: pending   ← 追踪字段：pending | passed | failed | skipped
- auditor_rounds: 0         ← 当前审查轮次
- auditor_summary: ""       ← 审查摘要（异常时写入原因）
- e2e_journeys: []          ← Orchestrator 编写的用户旅程测试用例路径（如 e2e/journey.login.ts）

### 实现要点
- {关键技术决策}
- {需要引用的设计文档章节}
- {开源复用方案}

### 验收标准
- [ ] {标准1}
- [ ] {标准2}

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
